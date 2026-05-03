import os
import json
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Environment
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    DEBUG = ENVIRONMENT == "development"

    # Firebase
    FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID")
    FIREBASE_PRIVATE_KEY = os.getenv("FIREBASE_PRIVATE_KEY", "").replace("\\n", "\n")
    FIREBASE_CLIENT_EMAIL = os.getenv("FIREBASE_CLIENT_EMAIL")
    FIREBASE_DATABASE_URL = os.getenv("FIREBASE_DATABASE_URL")

    # Garmin
    GARMIN_CLIENT_ID = os.getenv("GARMIN_CLIENT_ID")
    GARMIN_CLIENT_SECRET = os.getenv("GARMIN_CLIENT_SECRET")
    GARMIN_ACCESS_TOKEN = os.getenv("GARMIN_ACCESS_TOKEN")
    GARMIN_REFRESH_TOKEN = os.getenv("GARMIN_REFRESH_TOKEN")
    GARMIN_API_BASE = "https://healthapi.garmin.com/wellness-api/rest"

    # Claude
    CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
    CLAUDE_MODEL = "claude-3-5-sonnet-20241022"

    # CORS
    API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

    # Firebase service account config
    @classmethod
    def get_firebase_config(cls):
        return {
            "type": "service_account",
            "project_id": cls.FIREBASE_PROJECT_ID,
            "private_key_id": "key-id",
            "private_key": cls.FIREBASE_PRIVATE_KEY,
            "client_email": cls.FIREBASE_CLIENT_EMAIL,
            "client_id": "client-id",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_x509_cert_url": f"https://www.googleapis.com/robot/v1/metadata/x509/{cls.FIREBASE_CLIENT_EMAIL}"
        }

settings = Settings()
