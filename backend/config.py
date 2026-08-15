from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    APP_NAME: str = "share-tool-dashboard"
    DATABASE_URL: str = "sqlite:///./share_tool.db"
    DEBUG: bool = False
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:8000"]
    
    class Config:
        env_file = ".env"

settings = Settings()
