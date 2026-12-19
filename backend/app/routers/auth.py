from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import CurrentUser, get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.database.session import get_db
from app.models import Role, User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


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