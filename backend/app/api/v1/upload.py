import os
import uuid
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status, Request, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.core import (
    success_response,
    get_current_user,
    limiter
)
from app.services import video_service
from app.schemas.video import VideoCreate, VideoResponse

router = APIRouter(prefix="/upload", tags=["上传"])

UPLOAD_DIR = "uploads"
ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/gif", "image/webp"]
ALLOWED_VIDEO_TYPES = ["video/mp4", "video/webm", "video/quicktime", "video/x-matroska"]
MAX_IMAGE_SIZE = 2 * 1024 * 1024
MAX_VIDEO_SIZE = 100 * 1024 * 1024


def ensure_upload_dir():
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)


def get_file_extension(content_type: str) -> str:
    ext_map = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/gif": ".gif",
        "image/webp": ".webp",
        "video/mp4": ".mp4",
        "video/webm": ".webm",
        "video/quicktime": ".mov",
        "video/x-matroska": ".mkv"
    }
    return ext_map.get(content_type, ".bin")


def generate_filename(original_filename: str, content_type: str) -> str:
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_id = uuid.uuid4().hex[:8]
    ext = get_file_extension(content_type)
    return f"{timestamp}_{random_id}{ext}"


def get_video_extension(original_filename: str, content_type: str) -> str:
    if original_filename:
        _, ext = os.path.splitext(original_filename)
        if ext:
            return ext.lower()
    return get_file_extension(content_type)


def generate_video_filename(original_filename: str, content_type: str) -> str:
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_id = uuid.uuid4().hex[:8]
    ext = get_video_extension(original_filename, content_type)
    return f"{timestamp}_{random_id}{ext}"


@router.post("/image")
@limiter.limit("20/minute")
async def upload_image(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ensure_upload_dir()
    
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的图片类型。允许的类型: {', '.join(ALLOWED_IMAGE_TYPES)}"
        )
    
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)
    
    if file_size > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"图片大小超过限制。最大允许: {MAX_IMAGE_SIZE / 1024 / 1024}MB"
        )
    
    filename = generate_filename(file.filename or "", file.content_type or "image/jpeg")
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    image_url = f"/uploads/{filename}"
    
    return success_response(
        data={
            "filename": filename,
            "image_url": image_url,
            "url": image_url
        },
        message="上传成功"
    )


@router.post("/video")
@limiter.limit("10/minute")
async def upload_video(
    request: Request,
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    pet_id: Optional[int] = Form(None),
    thumbnail: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ensure_upload_dir()
    
    if file.content_type not in ALLOWED_VIDEO_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的视频类型。允许的类型: {', '.join(ALLOWED_VIDEO_TYPES)}"
        )
    
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)
    
    if file_size > MAX_VIDEO_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"视频大小超过限制。最大允许: {MAX_VIDEO_SIZE / 1024 / 1024}MB"
        )
    
    filename = generate_video_filename(file.filename or "", file.content_type or "video/mp4")
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    video_url = f"/uploads/{filename}"
    
    thumbnail_url: Optional[str] = None
    
    if thumbnail:
        thumb_content_type = thumbnail.content_type or "image/jpeg"
        if thumb_content_type in ALLOWED_IMAGE_TYPES:
            thumb_filename = generate_filename(
                thumbnail.filename or f"thumb_{filename}", 
                thumb_content_type
            )
            thumb_filename = f"thumb_{thumb_filename}"
            thumb_file_path = os.path.join(UPLOAD_DIR, thumb_filename)
            
            with open(thumb_file_path, "wb") as buffer:
                thumb_content = await thumbnail.read()
                buffer.write(thumb_content)
            
            thumbnail_url = f"/uploads/{thumb_filename}"
    
    video_create = VideoCreate(
        title=title,
        description=description,
        video_url=video_url,
        thumbnail_url=thumbnail_url,
        pet_id=pet_id,
        duration=0,
        file_size=file_size
    )
    
    video = video_service.create_video(db, video_create, current_user.id)
    
    return success_response(
        data={
            "id": video.id,
            "title": video.title,
            "video_url": video.video_url,
            "thumbnail_url": video.thumbnail_url,
            "status": video.status,
            "message": "视频上传成功，等待审核"
        },
        message="视频上传成功，等待审核"
    )


@router.get("/image/{filename}")
async def get_image(filename: str):
    ensure_upload_dir()
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文件不存在"
        )
    
    return FileResponse(file_path)


@router.get("/video/{filename}")
async def get_video(filename: str):
    ensure_upload_dir()
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="视频不存在"
        )
    
    return FileResponse(file_path)
