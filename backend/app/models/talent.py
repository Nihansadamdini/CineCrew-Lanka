import enum
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, Float,
    DateTime, ForeignKey, Enum, JSON, Index
)
from sqlalchemy.orm import relationship
from app.database.session import Base

class GenderEnum(str, enum.Enum):
    MALE = "Male"
    FEMALE = "Female"
    NON_BINARY = "Non-Binary"
    OTHER = "Other"

class PhotoEntityType(str, enum.Enum):
    TALENT = "talent"
    VENDOR = "vendor"
    LOCATION = "location"

class TalentProfile(Base):
    __tablename__ = "talent_profiles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)

    stage_name = Column(String(120), nullable=False, index=True)
    gender = Column(Enum(GenderEnum), nullable=False, index=True)
    age_min = Column(Integer, nullable=False, index=True)
    age_max = Column(Integer, nullable=False, index=True)
    height_cm = Column(Float, nullable=True)
    district = Column(String(60), nullable=False, index=True)

    languages = Column(JSON, nullable=False)
    skills = Column(JSON, nullable=False)

    bio = Column(Text, nullable=True)
    experience_years = Column(Integer, default=0, nullable=False)
    past_work = Column(Text, nullable=True)

    public_email = Column(String(150), nullable=True)
    public_phone = Column(String(30), nullable=True)

    profile_completion = Column(Integer, default=0, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="talent_profile")

class Photo(Base):
    __tablename__ = "photos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uploaded_by = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    entity_type = Column(Enum(PhotoEntityType), nullable=False)
    entity_id = Column(Integer, nullable=False)

    file_url = Column(String(500), nullable=False)
    fiile_name = Column(String(255), nullable=False)
    mime_type = Column(String(50), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)

    caption = Column(String(255), nullable=False)
    is_primary = Column(Boolean, default=False, nullable=False)
    display_order = Column(Integer, default=0, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("ix_photos_entity_lookup", "entity_type", "entity_id"),
    )