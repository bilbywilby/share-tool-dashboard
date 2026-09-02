"""File management router with enhanced security."""
import os
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
from models.user import User
from auth_utils import decode_access_token
from validators import sanitize_filename

router = APIRouter(prefix="/api/files", tags=["files"])
security = HTTPBearer()
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB limit

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Validate JWT token and return user."""
    token = credentials.credentials
    
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = int(payload.get("sub", 0))
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User not found or inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user

@router.get("")
@router.get("/")
async def list_files(user: User = Depends(get_current_user)):
    """List all files in upload directory."""
    files = []
    if os.path.isdir(UPLOAD_DIR):
        for f in os.listdir(UPLOAD_DIR):
            filepath = os.path.join(UPLOAD_DIR, f)
            if os.path.isfile(filepath):
                files.append({
                    "name": f,
                    "size": os.path.getsize(filepath),
                    "uploaded_by": user.username
                })
    return {"files": files, "count": len(files)}

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user)
):
    """Upload a file with validation."""
    
    # Sanitize filename
    original_name = file.filename or "unnamed"
    safe_name = sanitize_filename(original_name)
    
    if not safe_name:
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    # Check file size (read chunk by chunk to avoid memory issues)
    total_size = 0
    chunks = []
    while True:
        chunk = await file.read(8192)
        if not chunk:
            break
        total_size += len(chunk)
        if total_size > MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="File too large (max 50MB)")
        chunks.append(chunk)
    
    # Write file
    filepath = os.path.join(UPLOAD_DIR, safe_name)
    if os.path.exists(filepath):
        raise HTTPException(status_code=409, detail="File already exists")
    
    with open(filepath, "wb") as f:
        f.write(b"".join(chunks))
    
    return {
        "filename": safe_name,
        "size": total_size,
        "uploaded_by": user.username,
        "upload_time": datetime.utcnow().isoformat()
    }

@router.get("/{filename:path}")
async def download_file(
    filename: str,
    user: User = Depends(get_current_user)
):
    """Download a file."""
    # Sanitize filename
    safe_name = sanitize_filename(filename)
    filepath = os.path.join(UPLOAD_DIR, safe_name)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=filepath,
        filename=safe_name,
        media_type="application/octet-stream"
    )

@router.delete("/{filename:path}")
async def delete_file(
    filename: str,
    user: User = Depends(get_current_user)
):
    """Delete a file."""
    safe_name = sanitize_filename(filename)
    filepath = os.path.join(UPLOAD_DIR, safe_name)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="File not found")
    
    os.remove(filepath)
    return {"deleted": safe_name, "deleted_by": user.username}
