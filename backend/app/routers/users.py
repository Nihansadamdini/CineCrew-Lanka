from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import CurrentUser, Roles, get_current_user, require_role
from app.core.security import verify_password
from app.database.session import get_db
from app.models import User
from app.schemas.auth import UserResponse
from app.schemas.user import (
    DeleteAccountRequest,
    PrivacyResponse,
    PrivacyUpdate,
    UpdateProfileRequest,
)
from app.services.user_service import anonymize_user, get_or_create_privacy

router = APIRouter(prefix="/users", tags=["users"])

# Admin accounts are managed by the admin panel, not by self-service
NON_ADMIN_ROLES = (
    Roles.DIRECTOR_PRODUCER,
    Roles.TEAM_MEMBER,
    Roles.TALENT,
    Roles.SERVICE_PROVIDER,
    Roles.LOCATION_OWNER,
    Roles.SPONSOR,
)


@router.get("/me", response_model=UserResponse)
def read_me(current: CurrentUser = Depends(get_current_user), db: Session = Depends(get_db)):
    return UserResponse.from_user(db.get(User, current.id))


@router.put("/me", response_model=UserResponse)
def update_me(
    data: UpdateProfileRequest,
    current: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = db.get(User, current.id)
    user.full_name = data.full_name
    db.commit()
    db.refresh(user)
    return UserResponse.from_user(user)


@router.get("/me/privacy", response_model=PrivacyResponse)
def read_privacy(
    current: CurrentUser = Depends(require_role(*NON_ADMIN_ROLES)),
    db: Session = Depends(get_db),
):
    return PrivacyResponse(contact_visibility=get_or_create_privacy(db, current.id).contact_visibility)


@router.put("/me/privacy", response_model=PrivacyResponse)
def update_privacy(
    data: PrivacyUpdate,
    current: CurrentUser = Depends(require_role(*NON_ADMIN_ROLES)),
    db: Session = Depends(get_db),
):
    setting = get_or_create_privacy(db, current.id)
    setting.contact_visibility = data.contact_visibility
    db.commit()
    return PrivacyResponse(contact_visibility=setting.contact_visibility)


@router.delete("/me")
def delete_me(
    data: DeleteAccountRequest,
    current: CurrentUser = Depends(require_role(*NON_ADMIN_ROLES)),
    db: Session = Depends(get_db),
):
    user = db.get(User, current.id)
    if not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect password")
    anonymize_user(db, user)
    return {"message": "Your account and personal data have been deleted."}