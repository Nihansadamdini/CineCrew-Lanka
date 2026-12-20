from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func

from app.database.session import Base


class Consent(Base):
    __tablename__ = "consents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    consent_type = Column(String(50), nullable=False)
    policy_version = Column(String(20), nullable=False)
    accepted_at = Column(DateTime, nullable=False, server_default=func.now())