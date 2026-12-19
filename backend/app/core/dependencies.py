from typing import Optional
from fastapi import Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.models.role import Role  # Check if Role is in app.models.role or app.models.user

def get_current_user(db: Session = Depends(get_db)) -> User:
    user = db.query(User).filter(User.id == 1).first()
    if not user:
        role = db.query(Role).filter(Role.name == "talent").first()
        if not role:
            role = Role(name="talent")
            db.add(role)
            db.commit()
            db.refresh(role)

        user = User(
            id=1,
            email="test.talent@cinecrew.lk",
            full_name="Test Talent",
            password_hash="stub",
            role_id=role.id,
            is_active=True,
            is_verified=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user

def get_optional_user(db: Session = Depends(get_db)) -> Optional[User]:
    return db.query(User).filter(User.id == 1).first()