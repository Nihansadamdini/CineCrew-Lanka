from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.booking import AvailabilitySlot, Booking
from app.schemas.availability import (
    AvailabilityCheckOut,
    AvailabilityOut,
    SlotCreate,
    SlotOut,
)
from app.services.clash_service import BLOCKING_STATUSES, find_clashes

router = APIRouter(prefix="/availability", tags=["Availability"])


def _blocking_bookings(db: Session, user_id: int):
    """Accepted/Confirmed bookings for this person (these block their dates)."""
    return (
        db.query(Booking)
        .filter(
            Booking.target_user_id == user_id,
            Booking.status.in_(list(BLOCKING_STATUSES)),
        )
        .all()
    )


@router.post("/slots", response_model=SlotOut, status_code=201)
def create_slot(data: SlotCreate, db: Session = Depends(get_db)):
    if data.start_date > data.end_date:
        raise HTTPException(status_code=400, detail="start_date cannot be after end_date")
    slot = AvailabilitySlot(**data.model_dump())
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot


@router.delete("/slots/{slot_id}", status_code=204)
def delete_slot(slot_id: int, db: Session = Depends(get_db)):
    slot = db.query(AvailabilitySlot).filter(AvailabilitySlot.id == slot_id).first()
    if slot is None:
        raise HTTPException(status_code=404, detail="Slot not found")
    db.delete(slot)
    db.commit()


@router.get("/{user_id}", response_model=AvailabilityOut)
def get_availability(
    user_id: int,
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    slots_query = db.query(AvailabilitySlot).filter(AvailabilitySlot.user_id == user_id)
    if from_date:
        slots_query = slots_query.filter(AvailabilitySlot.end_date >= from_date)
    if to_date:
        slots_query = slots_query.filter(AvailabilitySlot.start_date <= to_date)
    slots = slots_query.order_by(AvailabilitySlot.start_date).all()

    booked = _blocking_bookings(db, user_id)
    if from_date:
        booked = [b for b in booked if b.end_date >= from_date]
    if to_date:
        booked = [b for b in booked if b.start_date <= to_date]

    return {"user_id": user_id, "slots": slots, "booked": booked}


@router.get("/{user_id}/check", response_model=AvailabilityCheckOut)
def check_availability(
    user_id: int,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
):
    if start_date > end_date:
        raise HTTPException(status_code=400, detail="start_date cannot be after end_date")
    clashes = find_clashes(start_date, end_date, _blocking_bookings(db, user_id))
    return {
        "user_id": user_id,
        "start_date": start_date,
        "end_date": end_date,
        "has_clash": len(clashes) > 0,
        "clashing_bookings": clashes,
    }