import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

BASE_DIR = Path(__file__).resolve().parent.parent.parent
STORAGE_DIR = BASE_DIR.parent / "storage"
MEDIA_DIR = STORAGE_DIR / "media"
EXPORTS_DIR = STORAGE_DIR / "exports"
UPLOADS_DIR = STORAGE_DIR / "uploads"

# Ensure directories exist
for directory in [STORAGE_DIR, MEDIA_DIR, EXPORTS_DIR, UPLOADS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

class Settings(BaseSettings):
    PROJECT_NAME: str = "Creator Studio AI - Video & Trend Intelligence"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-creator-studio-key-2026")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{STORAGE_DIR / 'creator_studio.db'}")
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "*"
    ]
    
    # External APIs
    YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY", "")
    ANTIGRAVITY_CLI_PATH: str = os.getenv("ANTIGRAVITY_CLI_PATH", "agy")
    
    # Default Providers
    DEFAULT_LLM_PROVIDER: str = "mock"
    DEFAULT_IMAGE_PROVIDER: str = "mock"
    DEFAULT_VIDEO_PROVIDER: str = "mock"
    DEFAULT_AUDIO_PROVIDER: str = "mock"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True, extra="ignore")

settings = Settings()
