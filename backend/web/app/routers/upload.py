import uuid
import logging
from datetime import datetime
from pathlib import Path
from io import BytesIO
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from PIL import Image

from app.models import User
from app.auth import get_current_active_user
from app.services.memory_manager import memory_monitored, get_memory_monitor

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/upload", tags=["Upload"])

UPLOAD_DIR = Path(__file__).parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_IMAGE_DIMENSION = 2048
THUMBNAIL_SIZE = 300
IMAGE_QUALITY = 85


def optimize_image(content: bytes, max_dimension: int = MAX_IMAGE_DIMENSION) -> tuple[bytes, int, int]:
    img = Image.open(BytesIO(content))
    
    original_width, original_height = img.size
    
    if max(original_width, original_height) > max_dimension:
        ratio = max_dimension / max(original_width, original_height)
        new_width = int(original_width * ratio)
        new_height = int(original_height * ratio)
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        width, height = new_width, new_height
    else:
        width, height = original_width, original_height
    
    if img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')
    
    output = BytesIO()
    img.save(output, format='JPEG', quality=IMAGE_QUALITY, optimize=True)
    optimized_content = output.getvalue()
    
    return optimized_content, width, height


@router.post("/image")
@memory_monitored
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="不支持的文件类型。仅支持 JPEG, PNG, GIF, WebP"
        )
    
    content = await file.read()
    original_size = len(content)
    
    if original_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="文件大小超过限制（最大 5MB）"
        )
    
    try:
        optimized_content, width, height = optimize_image(content)
        optimized_size = len(optimized_content)
        
        logger.info(f"Image optimized: {original_size} -> {optimized_size} bytes ({width}x{height})")
        
    except Exception as e:
        logger.error(f"Image optimization failed: {e}")
        optimized_content = content
        optimized_size = original_size
    
    ext = "jpg"
    filename = f"{datetime.now().strftime('%Y%m%d')}_{uuid.uuid4().hex[:8]}.{ext}"
    
    file_path = UPLOAD_DIR / filename
    with open(file_path, "wb") as f:
        f.write(optimized_content)
    
    memory_monitor = get_memory_monitor()
    memory_status = memory_monitor.check_memory_threshold()
    
    return {
        "url": f"/uploads/{filename}",
        "filename": filename,
        "original_size": original_size,
        "optimized_size": optimized_size,
        "dimensions": {"width": width, "height": height},
        "memory_status": {
            "current_mb": memory_status["current_mb"],
            "within_threshold": memory_status["within_threshold"]
        }
    }


@router.post("/image/thumbnail")
@memory_monitored
async def upload_thumbnail(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="不支持的文件类型。仅支持 JPEG, PNG, GIF, WebP"
        )
    
    content = await file.read()
    
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="文件大小超过限制（最大 5MB）"
        )
    
    try:
        img = Image.open(BytesIO(content))
        
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        
        img.thumbnail((THUMBNAIL_SIZE, THUMBNAIL_SIZE), Image.Resampling.LANCZOS)
        
        output = BytesIO()
        img.save(output, format='JPEG', quality=IMAGE_QUALITY, optimize=True)
        thumbnail_content = output.getvalue()
        
    except Exception as e:
        logger.error(f"Thumbnail generation failed: {e}")
        raise HTTPException(status_code=400, detail="图片处理失败")
    
    ext = "jpg"
    filename = f"{datetime.now().strftime('%Y%m%d')}_{uuid.uuid4().hex[:8]}_thumb.{ext}"
    
    file_path = UPLOAD_DIR / filename
    with open(file_path, "wb") as f:
        f.write(thumbnail_content)
    
    return {
        "url": f"/uploads/{filename}",
        "filename": filename,
        "size": len(thumbnail_content),
        "is_thumbnail": True
    }


@router.get("/uploads/{filename}")
async def get_uploaded_file(filename: str):
    file_path = UPLOAD_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    return FileResponse(file_path)
