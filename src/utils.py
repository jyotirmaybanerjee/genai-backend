import logging
import asyncio
from typing import List, Optional
from fastapi import HTTPException, UploadFile
from src.config import settings

def setup_logging() -> logging.Logger:
    """Setup and configure logging."""
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format=settings.log_format
    )
    return logging.getLogger(__name__)

async def process_uploaded_images(images: List[UploadFile]) -> List[bytes]:
    """Process uploaded images and return their bytes."""
    image_bytes_list = []
    
    for img in images:
        # Validate file size
        if img.size and img.size > settings.max_image_size_mb * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail=f"Image {img.filename} is too large. Maximum size is {settings.max_image_size_mb}MB"
            )
        
        # Validate file type
        if not img.content_type or not img.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400,
                detail=f"File {img.filename} is not a valid image"
            )
        
        try:
            content = await img.read()
            image_bytes_list.append(content)
            logging.info(f"Processed image {img.filename}: {len(content)} bytes")
        except Exception as e:
            logging.error(f"Error processing image {img.filename}: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Error processing image {img.filename}"
            )
    
    return image_bytes_list

def validate_prompt(prompt: str) -> None:
    """Validate prompt length and content."""
    if not prompt or not prompt.strip():
        raise HTTPException(
            status_code=400,
            detail="Prompt cannot be empty"
        )
    
    if len(prompt) > settings.max_prompt_length:
        raise HTTPException(
            status_code=400,
            detail=f"Prompt too long. Maximum length is {settings.max_prompt_length} characters"
        )

async def run_with_timeout(coro, timeout: int = None) -> any:
    """Run a coroutine with a timeout."""
    timeout = timeout or settings.request_timeout
    try:
        return await asyncio.wait_for(coro, timeout=timeout)
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=408,
            detail="Request timed out"
        )

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for security."""
    import re
    # Remove any non-alphanumeric characters except dots and hyphens
    sanitized = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    # Limit length
    return sanitized[:100]
