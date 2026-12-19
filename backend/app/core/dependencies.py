from typing import Optional
from fastapi import Depends
from sqlalchemy.orm import Session 
from app.database.session import get_db
from app.models.user import User

def get_current_user(db: Session = Depends(get_db)) -> User:
    """
    Tempory stub until Member 1 merges JWT authentication.
    Returns or auto-creates a test talent user (id=1) so endpoints can be tested.
    """
    user = db.query(User).filter(User.id == 1).first()
    if not user:
        user = User(id=1, email="test.talent@cinecrew.lk", full_name="Test Talent", role="talent")
        db.add(user)
        db.commit()
        db.refresh(user)
    return user

def get_optional_user(db: Session = Depends(get_db)) -> Optional[User]:
    return db.query(User).filter(User.id == 1).first()