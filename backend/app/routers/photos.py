from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.talent import Photo, PhotoEntityType
from app.schemas.photo import PhotoResponse
from app.services.photo_service import save_uploaded_photo, delete_photo_record

router = APIRouter(prefix="/api/v1/photos", tags=["Photos (Shared Media Service)"])

@router.post("/upload", response_model=PhotoResponse, status_code=status.HTTP_201_CREATED)
async def upload_photo(
    entity_type: PhotoEntityType = Form(...),
    entity_id: int = Form(...),
    caption: Optional[str] = Form(None),
    is_primary: bool = Form(False),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return await save_uploaded_photo(
        db=db,
        file=file,
        user_id=current_user.id,
        entity_type=entity_type,
        entity_id=entity_id,
        caption=caption,
        is_primary=is_primary,
    )

@router.get("/{entity_type}/{entity_id}", response_model=List[PhotoResponse])
def list_entity_photos(
    entity_type: PhotoEntityType,
    entity_id: int,
    db: Session = Depends(get_db),
):
    return (
        db.query(Photo)
        .filter(Photo.entity_type == entity_type, Photo.entity_id == entity_id)
        .order_by(Photo.is_primary.desc(), Photo.display_order.asc())
        .all()
    )

@router.patch("/{photo_id}/primary", response_model=PhotoResponse)
def set_primary_photo(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    photo = db.query(Photo).filter(Photo.id == photo_id).first()
    if not photo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found.")
    if photo.uploaded_by != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to modify this photo.")

    db.query(Photo).filter(
        Photo.entity_type == photo.entity_type,
        Photo.entity_id == photo.entity_id,
    ).update({"is_primary": False})

    photo.is_primary = True
    db.commit()
    db.refresh(photo)
    return photo

@router.delete("/{photo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_photo(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    photo = db.query(Photo).filter(Photo.id == photo_id).first()
    if not photo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found.")
    if photo.uploaded_by != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this photo.")

    delete_photo_record(db, photo)
    return None