from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.database.session import Base 

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(150), unique=True, index=True, nullable=False)
    full_name = Column(String(120), nullable=False)
    role = Column(String(30), default="talent", nullable=False)

    talent_profile = relationship(
        "TalentProfile", 
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )