from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import os

class Settings(BaseSettings):
    PROJECT_NAME: str = "DataSentry"
    PROJECT_DESCRIPTION: str = "Individual Document Privacy Protection Platform"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    
    # Base Application Data Directory (Local-first storage)
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    DATA_DIR: str = os.getenv("DATA_DIR", os.path.join(BASE_DIR, "DataSentryData"))
    
    # Dedicated Storage Architecture
    DATABASE_DIR: str = os.path.join(DATA_DIR, "database")
    DOCUMENTS_DIR: str = os.path.join(DATA_DIR, "documents", "originals")
    PROCESSED_DIR: str = os.path.join(DATA_DIR, "processed", "redacted")
    REPORTS_DIR: str = os.path.join(DATA_DIR, "reports")
    TEMPORARY_DIR: str = os.path.join(DATA_DIR, "temporary")
    LOGS_DIR: str = os.path.join(DATA_DIR, "logs")
    
    # SQLite Database Path
    DATABASE_PATH: str = os.path.join(DATABASE_DIR, "datasentry.db")
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        f"sqlite+aiosqlite:///{os.path.abspath(DATABASE_PATH).replace(os.sep, '/')}"
    )
    
    # CORS (Restricted to localhost for local-first single user)
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
    
    # File limits
    MAX_FILE_SIZE_MB: int = 25
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".docx", ".png", ".jpg", ".jpeg", ".tiff", ".tif"]
    
    # OCR
    TESSERACT_CMD: str = os.getenv("TESSERACT_CMD", "")

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True, extra="allow")

settings = Settings()

# Ensure all application storage directories exist
os.makedirs(settings.DATABASE_DIR, exist_ok=True)
os.makedirs(settings.DOCUMENTS_DIR, exist_ok=True)
os.makedirs(settings.PROCESSED_DIR, exist_ok=True)
os.makedirs(settings.REPORTS_DIR, exist_ok=True)
os.makedirs(settings.TEMPORARY_DIR, exist_ok=True)
os.makedirs(settings.LOGS_DIR, exist_ok=True)
