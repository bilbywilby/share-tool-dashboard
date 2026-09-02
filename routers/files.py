from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
import os
import hashlib
from datetime import datetime
from typing import List
from config import settings
from database import get_db
from models import User, File
from auth import get_current_user, get_optional_user

router = APIRouter(prefix="/api/files", tags=["files"])

UPLOAD_DIR = "/home/droid/share-tool-dashboard/uploads"
ALLOWED_EXTENSIONS = {'.txt', '.pdf', '.doc', '.docx', '.png', '.jpg', '.jpeg', '.gif', '.mp4', '.zip'}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB


def calculate_checksum(file_content: bytes) -> str:
    """Calculate SHA256 checksum"""
    return hashlib.sha256(file_content).hexdigest()


def get_file_extension(filename: str) -> str:
    """Get file extension lowercase"""
    return os.path.splitext(filename)[1].lower()


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage"""
    import re
    # Remove dangerous characters
    safe = re.sub(r'[^\w\.\-\ ]', '', filename)
    # Replace spaces with underscores
    safe = safe.replace(' ', '_')
    # Truncate if too long
    if len(safe) > 200:
        base, ext = os.path.splitext(safe)
        safe = base[:200-len(ext)] + ext
    return safe.strip()


@router.post("/")
async def upload_file(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload a file"""
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    ext = get_file_extension(file.filename)
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type {ext} not allowed. Allowed: {ALLOWED_EXTENSIONS}"
        )
    
    # Read file content
    content = await file.read()
    
    # Check size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)}MB"
        )
    
    # Calculate checksum for deduplication
    checksum = calculate_checksum(content)
    
    # Check if duplicate exists
    existing = db.query(File).filter(File.checksum == checksum, File.owner_id == current_user.id).first()
    if existing:
        return {
            "id": existing.id,
            "filename": existing.original_filename,
            "size": existing.file_size,
            "duplicate": True,
            "message": "File already exists"
        }
    
    # Sanitize and create unique filename
    safe_name = sanitize_filename(file.filename)
    unique_filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.urandom(4).hex()}_{safe_name}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # Ensure upload directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Save file
    with open(file_path, "wb") as f:
        f.write(content)
    
    # Create database record
    db_file = File(
        filename=unique_filename,
        original_filename=safe_name,
        file_path=file_path,
        file_size=len(content),
        mime_type=file.content_type,
        checksum=checksum,
        owner_id=current_user.id
    )
    
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    
    return {
        "id": db_file.id,
        "filename": db_file.original_filename,
        "size": db_file.file_size,
        "checksum": db_file.checksum,
        "upload_date": db_file.created_at.isoformat()
    }


@router.get("/")
async def list_files(
    skip: int = 0,
    limit: int = 100,
    sort_by: str = "created_at",
    order: str = "desc",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List user's files with pagination"""
    # Sort validation
    valid_sort = ["created_at", "file_size", "filename", "download_count"]
    if sort_by not in valid_sort:
        sort_by = "created_at"
    
    # Query
    query = db.query(File).filter(File.owner_id == current_user.id)
    
    # Order
    sort_field = getattr(File, sort_by)
    query = query.order_by(sort_field.desc() if order == "desc" else sort_field.asc())
    
    # Pagination
    total = query.count()
    files = query.offset(skip).limit(limit).all()
    
    return {
        "files": [
            {
                "id": f.id,
                "filename": f.original_filename,
                "size": f.file_size,
                "mime_type": f.mime_type,
                "created_at": f.created_at.isoformat(),
                "download_count": f.download_count,
                "is_public": f.is_public
            }
            for f in files
        ],
        "pagination": {
            "total": total,
            "skip": skip,
            "limit": limit,
            "pages": (total + limit - 1) // limit
        }
    }


@router.get("/{file_id}")
async def get_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get file details"""
    db_file = db.query(File).filter(
        File.id == file_id,
        File.owner_id == current_user.id
    ).first()
    
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    return {
        "id": db_file.id,
        "filename": db_file.original_filename,
        "original_filename": db_file.filename,
        "size": db_file.file_size,
        "mime_type": db_file.mime_type,
        "checksum": db_file.checksum,
        "created_at": db_file.created_at.isoformat(),
        "download_count": db_file.download_count,
        "is_public": db_file.is_public
    }


@router.get("/{file_id}/download")
async def download_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Download file"""
    db_file = db.query(File).filter(
        File.id == file_id,
        File.owner_id == current_user.id
    ).first()
    
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    if not os.path.exists(db_file.file_path):
        raise HTTPException(status_code=404, detail="File no longer exists")
    
    # Update download count
    db_file.download_count += 1
    db.commit()
    
    return FileResponse(
        db_file.file_path,
        filename=db_file.original_filename,
        media_type=db_file.mime_type or "application/octet-stream"
    )


@router.delete("/{file_id}")
async def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete file"""
    db_file = db.query(File).filter(
        File.id == file_id,
        File.owner_id == current_user.id
    ).first()
    
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Delete physical file
    if os.path.exists(db_file.file_path):
        os.remove(db_file.file_path)
    
    # Delete database record
    db.delete(db_file)
    db.commit()
    
    return {"message": "File deleted successfully"}


@router.patch("/{file_id}/public")
async def toggle_public(
    file_id: int,
    is_public: bool,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Toggle file visibility"""
    db_file = db.query(File).filter(
        File.id == file_id,
        File.owner_id == current_user.id
    ).first()
    
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")
    
    db_file.is_public = is_public
    db.commit()
    
    return {
        "id": db_file.id,
        "is_public": db_file.is_public,
        "share_url": f"{settings.CORS_ORIGINS[0]}/shared/{db_file.id}" if is_public else None
    }
