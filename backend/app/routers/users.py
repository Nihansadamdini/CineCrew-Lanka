from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import CurrentUser, get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.auth import UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
def read_me(current: CurrentUser = Depends(get_current_user), db: Session = Depends(get_db)):
    return UserResponse.from_user(db.get(User, current.id))