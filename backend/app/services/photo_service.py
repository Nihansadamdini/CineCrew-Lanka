import os
import uuid
from pathlib import Path
from typing import Optional
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models.talent import Photo, PhotoEntityType, TalentProfile
from app.services.talent_service import calculate_completion

ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB limit
UPLOAD_BASE_DIR = Path("uploads")

def _sync_talent_completion(db: Session, entity_type: PhotoEntityType, entity_id: int) -> None:
    if entity_type != PhotoEntityType.TALENT:
        return
    profile = db.query(TalentProfile).filter(TalentProfile.id == entity_id).first()
    if profile:
        photo_count = (
            db.query(Photo)
            .filter(Photo.entity_type == PhotoEntityType.TALENT, Photo.entity_id == entity_id)
            .count()
        )
        profile.profile_completion = calculate_completion(profile, photo_count)
        db.commit()

async def save_uploaded_photo(
    db: Session,
    file: UploadFile,
    user_id: int,
    entity_type: PhotoEntityType,
    entity_id: int,
    caption: Optional[str] = None,
    is_primary: bool = False,
) -> Photo:
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Only JPEG, PNG, and WebP images are allowed.",
        )

    contents = await file.read()
    file_size = len(contents)

    if file_size == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")
    if file_size > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds the 5 MB limit.",
        )

    # Save file under uploads/<entity_type>/<entity_id>/
    target_dir = UPLOAD_BASE_DIR / entity_type.value / str(entity_id)
    target_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(file.filename or "image.jpg").suffix.lower() or ".jpg"
    unique_name = f"{uuid.uuid4().hex}{ext}"
    file_path = target_dir / unique_name

    with open(file_path, "wb") as f:
        f.write(contents)

    existing_count = (
        db.query(Photo)
        .filter(Photo.entity_type == entity_type, Photo.entity_id == entity_id)
        .count()
    )
    if existing_count == 0:
        is_primary = True

    if is_primary:
        db.query(Photo).filter(
            Photo.entity_type == entity_type,
            Photo.entity_id == entity_id,
            Photo.is_primary == True,
        ).update({"is_primary": False})

    photo = Photo(
        uploaded_by=user_id,
        entity_type=entity_type,
        entity_id=entity_id,
        file_url=f"/uploads/{entity_type.value}/{entity_id}/{unique_name}",
        file_name=file.filename or unique_name,
        mime_type=file.content_type,
        file_size_bytes=file_size,
        caption=caption,
        is_primary=is_primary,
        display_order=existing_count,
    )

    db.add(photo)
    db.commit()
    db.refresh(photo)

    _sync_talent_completion(db, entity_type, entity_id)
    return photo

def delete_photo_record(db: Session, photo: Photo) -> None:
    entity_type = photo.entity_type
    entity_id = photo.entity_id
    was_primary = photo.is_primary

    # Remove physical file from disk if it exists
    relative_path = photo.file_url.lstrip("/")
    if os.path.exists(relative_path):
        os.remove(relative_path)

    db.delete(photo)
    db.commit()

    # Promote the next photo to primary if the primary photo was deleted
    if was_primary:
        next_photo = (
            db.query(Photo)
            .filter(Photo.entity_type == entity_type, Photo.entity_id == entity_id)
            .order_by(Photo.display_order.asc())
            .first()
        )
        if next_photo:
            next_photo.is_primary = True
            db.commit()

    _sync_talent_completion(db, entity_type, entity_id)