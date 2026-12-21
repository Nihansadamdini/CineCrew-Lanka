from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.deps import CurrentUser, get_current_user
from app.core.security import (
    create_access_token,
    generate_reset_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.database.session import get_db
from app.models import Consent, PasswordResetToken, PrivacySetting, Role, User
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserResponse,
)
from app.services.email_service import send_email
from app.services.user_service import DEFAULT_CONTACT_VISIBILITY

router = APIRouter(prefix="/auth", tags=["auth"])


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    email = data.email.lower()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists")

    role = db.query(Role).filter(Role.name == data.role).first()
    if role is None:
        raise HTTPException(status_code=500, detail="Roles are not set up. Run: python -m app.database.seed")

    user = User(
        full_name=data.full_name,
        email=email,
        password_hash=hash_password(data.password),
        role_id=role.id,
    )
    db.add(user)
    db.flush()  # gives user.id without committing yet

    db.add(Consent(user_id=user.id, consent_type="privacy_policy", policy_version=settings.POLICY_VERSION))
    db.add(PrivacySetting(user_id=user.id, contact_visibility=DEFAULT_CONTACT_VISIBILITY))
    db.commit()
    db.refresh(user)
    return UserResponse.from_user(user)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.lower()).first()

    # Same message for wrong email and wrong password (do not reveal which one)
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="This account is deactivated")

    token = create_access_token(user.id, user.role.name)
    return TokenResponse(access_token=token, user=UserResponse.from_user(user))


@router.post("/logout")
def logout(_: CurrentUser = Depends(get_current_user)):
    # JWT is stateless: the frontend deletes the token. This endpoint exists for the API contract.
    return {"message": "Logged out"}


@router.post("/forgot-password")
def forgot_password(data: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.lower()).first()

    if user is not None and user.is_active:
        token = generate_reset_token()
        db.add(
            PasswordResetToken(
                user_id=user.id,
                token_hash=hash_token(token),
                expires_at=utc_now() + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES),
            )
        )
        db.commit()

        link = f"{settings.FRONTEND_URL}/auth/reset-password?token={token}"
        body = (
            f"Hello {user.full_name},\n\n"
            f"Use this link to reset your CineCrew Lanka password "
            f"(valid for {settings.PASSWORD_RESET_EXPIRE_MINUTES} minutes):\n{link}\n\n"
            f"If you did not ask for this, you can ignore this email."
        )
        try:
            send_email(user.email, "Reset your CineCrew Lanka password", body)
        except Exception as exc:  # never reveal email problems to the caller
            print(f"[email error] {exc}")

    # Same answer whether the email exists or not
    return {"message": "If an account with that email exists, a reset link has been sent."}


@router.post("/reset-password")
def reset_password(data: ResetPasswordRequest, db: Session = Depends(get_db)):
    record = (
        db.query(PasswordResetToken)
        .filter(PasswordResetToken.token_hash == hash_token(data.token))
        .first()
    )
    if record is None or record.used or record.expires_at < utc_now():
        raise HTTPException(status_code=400, detail="This reset link is invalid or has expired")

    user = db.get(User, record.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=400, detail="This reset link is invalid or has expired")

    user.password_hash = hash_password(data.new_password)
    # One-time use: mark this token used and cancel any other open tokens
    db.query(PasswordResetToken).filter(
        PasswordResetToken.user_id == user.id, PasswordResetToken.used.is_(False)
    ).update({"used": True})
    db.commit()
    return {"message": "Password updated. You can now log in."}