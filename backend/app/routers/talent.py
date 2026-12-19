from typing import List, Optional
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.dependencies import get_current_user, get_optional_user
from app.models.talent import TalentProfile, Photo, PhotoEntityType
from app.schemas.talent import (
    TalentProfileCreate,
    TalentProfileUpdate,
    TalentProfileResponse,
)
from app.services.talent_service import (
    calculate_completion,
    trigger_ai_reembed,
    attach_photos_and_apply_privacy,
)

router = APIRouter(prefix="/api/v1/talents", tags=["Talent Profiles"])

@router.post("/", response_model=TalentProfileResponse, status_code=status.HTTP_201_CREATED)
def create_talent_profile(
    payload: TalentProfileCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role.name != "talent":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only users with the 'talent' role can create a talent profile.",
        )

    existing = db.query(TalentProfile).filter(TalentProfile.user_id == current_user.id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Talent profile already exists for this user.",
        )

    profile = TalentProfile(**payload.model_dump(), user_id=current_user.id)
    profile.profile_completion = calculate_completion(profile, photo_count=0)

    db.add(profile)
    db.commit()
    db.refresh(profile)

    background_tasks.add_task(trigger_ai_reembed, profile.id)

    return attach_photos_and_apply_privacy(db, profile, viewer_user_id=current_user.id)

@router.get("/me", response_model=TalentProfileResponse)
def get_my_talent_profile(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    profile = db.query(TalentProfile).filter(TalentProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Talent profile not found. Please complete registration.",
        )

    return attach_photos_and_apply_privacy(db, profile, viewer_user_id=current_user.id)

@router.get("/", response_model=List[TalentProfileResponse])
def list_talent_profiles(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    district: Optional[str] = None,
    gender: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_optional_user),
):
    query = db.query(TalentProfile).filter(TalentProfile.is_active == True)

    if district:
        query = query.filter(TalentProfile.district.ilike(f"%{district}%"))
    if gender:
        query = query.filter(TalentProfile.gender == gender)

    profiles = query.offset(skip).limit(limit).all()
    viewer_id = current_user.id if current_user else None
    can_view_contact = bool(current_user and current_user.role.name in ["director", "admin"])

    return [
        attach_photos_and_apply_privacy(db, p, viewer_user_id=viewer_id, can_view_contact=can_view_contact)
        for p in profiles
    ]

@router.get("/{talent_id}", response_model=TalentProfileResponse)
def get_talent_profile_by_id(
    talent_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_optional_user),
):
    profile = db.query(TalentProfile).filter(TalentProfile.id == talent_id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Talent profile not found.")

    viewer_id = current_user.id if current_user else None
    can_view_contact = bool(current_user and current_user.role.name in ["director", "admin"])

    return attach_photos_and_apply_privacy(db, profile, viewer_user_id=viewer_id, can_view_contact=can_view_contact)

@router.put("/me", response_model=TalentProfileResponse)
def update_my_talent_profile(
    payload: TalentProfileUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    profile = db.query(TalentProfile).filter(TalentProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Talent profile not found.")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)

    if profile.age_max < profile.age_min:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="age_max cannot be less than age_min.",
        )

    photo_count = (
        db.query(Photo)
        .filter(Photo.entity_type == PhotoEntityType.TALENT, Photo.entity_id == profile.id)
        .count()
    )
    profile.profile_completion = calculate_completion(profile, photo_count)

    db.commit()
    db.refresh(profile)

    background_tasks.add_task(trigger_ai_reembed, profile.id)

    return attach_photos_and_apply_privacy(db, profile, viewer_user_id=current_user.id)

@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_talent_profile(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    profile = db.query(TalentProfile).filter(TalentProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Talent profile not found.")

    db.delete(profile)
    db.commit()
    return None