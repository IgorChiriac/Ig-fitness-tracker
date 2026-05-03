import firebase_admin
from firebase_admin import credentials, firestore, storage
from datetime import datetime
from typing import Optional, List, Dict, Any
from app.config import settings
from app.models import DailyMetrics, UserProfile, Document, ChatMessage

class FirebaseService:
    def __init__(self):
        if not firebase_admin._apps:
            cred = credentials.Certificate(settings.get_firebase_config())
            firebase_admin.initialize_app(cred, {
                'databaseURL': settings.FIREBASE_DATABASE_URL
            })

        self.db = firestore.client()
        self.bucket = storage.bucket()

    # ===== User Operations =====
    def create_user(self, user_id: str, email: str, display_name: Optional[str] = None) -> bool:
        """Create a new user profile"""
        try:
            user_data = {
                "user_id": user_id,
                "email": email,
                "display_name": display_name or email.split("@")[0],
                "garmin_connected": False,
                "created_at": datetime.utcnow(),
                "last_sync": None
            }
            self.db.collection("users").document(user_id).set(user_data)
            return True
        except Exception as e:
            print(f"Error creating user: {e}")
            return False

    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user profile"""
        try:
            doc = self.db.collection("users").document(user_id).get()
            return doc.to_dict() if doc.exists else None
        except Exception as e:
            print(f"Error getting user: {e}")
            return None

    def update_user(self, user_id: str, updates: Dict[str, Any]) -> bool:
        """Update user profile"""
        try:
            self.db.collection("users").document(user_id).update(updates)
            return True
        except Exception as e:
            print(f"Error updating user: {e}")
            return False

    # ===== Fitness Data Operations =====
    def save_daily_metrics(self, user_id: str, metrics: DailyMetrics) -> bool:
        """Save daily fitness metrics"""
        try:
            metrics_data = metrics.model_dump()
            self.db.collection("users").document(user_id).collection("fitness_data").document(metrics.date).set(metrics_data)
            return True
        except Exception as e:
            print(f"Error saving daily metrics: {e}")
            return False

    def get_daily_metrics(self, user_id: str, date: str) -> Optional[Dict[str, Any]]:
        """Get metrics for a specific date"""
        try:
            doc = self.db.collection("users").document(user_id).collection("fitness_data").document(date).get()
            return doc.to_dict() if doc.exists else None
        except Exception as e:
            print(f"Error getting daily metrics: {e}")
            return None

    def get_metrics_range(self, user_id: str, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """Get metrics for a date range"""
        try:
            docs = self.db.collection("users").document(user_id).collection("fitness_data")\
                .where("date", ">=", start_date)\
                .where("date", "<=", end_date)\
                .order_by("date")\
                .stream()
            return [doc.to_dict() for doc in docs]
        except Exception as e:
            print(f"Error getting metrics range: {e}")
            return []

    def get_latest_metrics(self, user_id: str, days: int = 30) -> List[Dict[str, Any]]:
        """Get latest N days of metrics"""
        try:
            docs = self.db.collection("users").document(user_id).collection("fitness_data")\
                .order_by("date", direction=firestore.Query.DESCENDING)\
                .limit(days)\
                .stream()
            return [doc.to_dict() for doc in docs]
        except Exception as e:
            print(f"Error getting latest metrics: {e}")
            return []

    def update_last_sync(self, user_id: str) -> bool:
        """Update last sync timestamp"""
        try:
            self.db.collection("users").document(user_id).update({
                "last_sync": datetime.utcnow()
            })
            return True
        except Exception as e:
            print(f"Error updating last sync: {e}")
            return False

    # ===== Chat Operations =====
    def save_chat_message(self, user_id: str, session_id: str, message: ChatMessage) -> bool:
        """Save a chat message"""
        try:
            message_data = message.model_dump()
            self.db.collection("users").document(user_id).collection("chat_sessions")\
                .document(session_id).collection("messages").add(message_data)
            return True
        except Exception as e:
            print(f"Error saving chat message: {e}")
            return False

    def get_chat_history(self, user_id: str, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get chat history for a session"""
        try:
            docs = self.db.collection("users").document(user_id).collection("chat_sessions")\
                .document(session_id).collection("messages")\
                .order_by("timestamp", direction=firestore.Query.DESCENDING)\
                .limit(limit)\
                .stream()
            messages = [doc.to_dict() for doc in docs]
            return list(reversed(messages))  # Reverse to get chronological order
        except Exception as e:
            print(f"Error getting chat history: {e}")
            return []

    def create_chat_session(self, user_id: str, session_id: str) -> bool:
        """Create a new chat session"""
        try:
            session_data = {
                "session_id": session_id,
                "user_id": user_id,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            self.db.collection("users").document(user_id).collection("chat_sessions")\
                .document(session_id).set(session_data)
            return True
        except Exception as e:
            print(f"Error creating chat session: {e}")
            return False

    # ===== Document Operations =====
    def save_document_metadata(self, user_id: str, document: Document) -> bool:
        """Save document metadata"""
        try:
            doc_data = document.model_dump()
            self.db.collection("users").document(user_id).collection("documents")\
                .document(document.document_id).set(doc_data)
            return True
        except Exception as e:
            print(f"Error saving document metadata: {e}")
            return False

    def get_user_documents(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all documents for a user"""
        try:
            docs = self.db.collection("users").document(user_id).collection("documents")\
                .order_by("uploaded_at", direction=firestore.Query.DESCENDING)\
                .stream()
            return [doc.to_dict() for doc in docs]
        except Exception as e:
            print(f"Error getting documents: {e}")
            return []

    def get_document(self, user_id: str, document_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific document metadata"""
        try:
            doc = self.db.collection("users").document(user_id).collection("documents")\
                .document(document_id).get()
            return doc.to_dict() if doc.exists else None
        except Exception as e:
            print(f"Error getting document: {e}")
            return None

    def upload_file_to_storage(self, user_id: str, file_path: str, file_content: bytes) -> Optional[str]:
        """Upload file to Cloud Storage"""
        try:
            storage_path = f"medical_documents/{user_id}/{file_path}"
            blob = self.bucket.blob(storage_path)
            blob.upload_from_string(file_content)
            return storage_path
        except Exception as e:
            print(f"Error uploading file: {e}")
            return None

    def download_file_from_storage(self, storage_path: str) -> Optional[bytes]:
        """Download file from Cloud Storage"""
        try:
            blob = self.bucket.blob(storage_path)
            return blob.download_as_bytes()
        except Exception as e:
            print(f"Error downloading file: {e}")
            return None

firebase_service = FirebaseService()
