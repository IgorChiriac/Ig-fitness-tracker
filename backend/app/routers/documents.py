from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from typing import Optional
import uuid
from datetime import datetime
from app.models import Document
from app.services.firebase_service import firebase_service

router = APIRouter(prefix="/documents", tags=["documents"])

async def get_current_user(authorization: Optional[str] = None) -> str:
    """Extract user ID from auth header"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    user_id = authorization.replace("Bearer ", "")
    return user_id

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    description: Optional[str] = None,
    user_id: str = Depends(get_current_user)
):
    """Upload a medical document"""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")

        # Read file content
        content = await file.read()

        # Generate document ID
        document_id = str(uuid.uuid4())

        # Get file type
        file_extension = file.filename.split(".")[-1].lower()
        allowed_types = ["pdf", "jpg", "jpeg", "png", "txt", "docx", "doc"]

        if file_extension not in allowed_types:
            raise HTTPException(status_code=400, detail=f"File type not allowed. Allowed: {allowed_types}")

        # Upload to cloud storage
        storage_path = firebase_service.upload_file_to_storage(user_id, file.filename, content)

        if not storage_path:
            raise HTTPException(status_code=500, detail="Failed to upload file")

        # Save document metadata
        doc = Document(
            document_id=document_id,
            user_id=user_id,
            file_name=file.filename,
            file_type=file_extension,
            storage_path=storage_path,
            description=description or ""
        )

        if not firebase_service.save_document_metadata(user_id, doc):
            raise HTTPException(status_code=500, detail="Failed to save document metadata")

        return {
            "document_id": document_id,
            "file_name": file.filename,
            "storage_path": storage_path,
            "uploaded_at": datetime.utcnow().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/list")
async def list_documents(user_id: str = Depends(get_current_user)):
    """List all documents for user"""
    try:
        documents = firebase_service.get_user_documents(user_id)

        return {
            "documents": documents,
            "total": len(documents)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{document_id}")
async def get_document(document_id: str, user_id: str = Depends(get_current_user)):
    """Get document metadata"""
    try:
        doc = firebase_service.get_document(user_id, document_id)

        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        return doc

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{document_id}")
async def delete_document(document_id: str, user_id: str = Depends(get_current_user)):
    """Delete a document"""
    try:
        doc = firebase_service.get_document(user_id, document_id)

        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        # In production, also delete from storage
        # firebase_service.delete_file_from_storage(doc["storage_path"])

        # Delete metadata from Firestore
        db = firebase_service.db
        db.collection("users").document(user_id).collection("documents").document(document_id).delete()

        return {"message": "Document deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
