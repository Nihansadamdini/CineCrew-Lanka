from datetime import datetime

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database.session import Base


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    production_id = Column(Integer, ForeignKey("productions.id", ondelete="CASCADE"), nullable=False, index=True)
    director_id = Column(Integer, nullable=False, index=True)
    # one receiver per request: a talent, vendor or location owner
    target_user_id = Column(Integer, nullable=False, index=True)
    target_type = Column(String(20), nullable=False)  # talent / vendor / location
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    details = Column(Text, nullable=True)
    # Requested, Accepted, Declined, Confirmed, Cancelled
    status = Column(String(20), nullable=False, default="Requested", index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    history = relationship("BookingStatusHistory", back_populates="booking", cascade="all, delete-orphan")


class BookingStatusHistory(Base):
    __tablename__ = "booking_status_history"

    id = Column(Integer, primary_key=True)
    booking_id = Column(Integer, ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False, index=True)
    old_status = Column(String(20), nullable=True)  # empty for the first entry
    new_status = Column(String(20), nullable=False)
    changed_by = Column(Integer, nullable=False)
    changed_at = Column(DateTime, default=datetime.utcnow)

    booking = relationship("Booking", back_populates="history")


class AvailabilitySlot(Base):
    __tablename__ = "availability_slots"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    slot_type = Column(String(20), nullable=False, default="available")  # available / blocked
    note = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)