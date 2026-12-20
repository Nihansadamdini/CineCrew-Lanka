from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func

from app.database.session import Base


class PrivacySetting(Base):
    __tablename__ = "privacy_settings"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    contact_visibility = Column(String(20), nullable=False, default="after_booking")
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())