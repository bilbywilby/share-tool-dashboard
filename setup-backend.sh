#!/bin/bash
set -euo pipefail

cd ~/share-tool-dashboard
mkdir -p backend/{api,models,services,migrations,tests,cli}
mkdir -p backend/tests/__pycache__

cat > backend/requirements.txt << 'REQ_EOF'
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
alembic==1.13.0
python-dotenv==1.0.0
pytest==7.4.3
pydantic-settings==2.1.0
REQ_EOF

cat > backend/config.py << 'CONFIG_EOF'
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
CONFIG_EOF

cat > backend/main.py << 'MAIN_EOF'
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config import settings

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "healthy"}
MAIN_EOF

touch backend/__init__.py backend/api/__init__.py backend/models/__init__.py backend/services/__init__.py

python3 -m venv backend/.venv
source backend/.venv/bin/activate
pip install --upgrade pip
pip install -r backend/requirements.txt
