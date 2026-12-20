from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.booking import Booking, BookingStatusHistory
from app.schemas.booking import (
    ActionBody,
    BookingCreate,
    BookingCreateOut,
    BookingDetailOut,
    BookingOut,
)
from app.services.clash_service import BLOCKING_STATUSES, find_clashes

router = APIRouter(prefix="/bookings", tags=["Bookings"])


def _notify(user_id: int, kind: str, message: str):
    """Placeholder. Replace with Member 6's notify(user, type, message) when it is ready."""
    pass


def _get_booking(db: Session, booking_id: int) -> Booking:
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


def _blocking_for(db: Session, user_id: int, exclude_id: int = None):
    query = db.query(Booking).filter(
        Booking.target_user_id == user_id,
        Booking.status.in_(list(BLOCKING_STATUSES)),
    )
    if exclude_id is not None:
        query = query.filter(Booking.id != exclude_id)
    return query.all()


def _change_status(db: Session, booking: Booking, new_status: str, actor_id: int):
    old_status = booking.status
    booking.status = new_status
    db.add(
        BookingStatusHistory(
            booking_id=booking.id,
            old_status=old_status,
            new_status=new_status,
            changed_by=actor_id,
        )
    )
    db.commit()
    db.refresh(booking)


@router.post("", response_model=BookingCreateOut, status_code=201)
def create_booking(data: BookingCreate, db: Session = Depends(get_db)):
    if data.start_date > data.end_date:
        raise HTTPException(status_code=400, detail="start_date cannot be after end_date")

    clashes = find_clashes(data.start_date, data.end_date, _blocking_for(db, data.target_user_id))

    booking = Booking(**data.model_dump(), status="Requested")
    db.add(booking)
    db.flush()  # gives the booking an id before we save the history row
    db.add(
        BookingStatusHistory(
            booking_id=booking.id,
            old_status=None,
            new_status="Requested",
            changed_by=data.director_id,
        )
    )
    db.commit()
    db.refresh(booking)

    _notify(data.target_user_id, "booking_requested", f"New booking request #{booking.id}")

    result = BookingCreateOut.model_validate(booking)
    result.clash_warning = len(clashes) > 0
    result.clashing_booking_ids = [c.id for c in clashes]
    return result


@router.get("/director/{director_id}", response_model=List[BookingOut])
def director_bookings(director_id: int, db: Session = Depends(get_db)):
    return (
        db.query(Booking)
        .filter(Booking.director_id == director_id)
        .order_by(Booking.created_at.desc())
        .all()
    )


@router.get("/inbox/{user_id}", response_model=List[BookingOut])
def inbox(user_id: int, db: Session = Depends(get_db)):
    return (
        db.query(Booking)
        .filter(Booking.target_user_id == user_id)
        .order_by(Booking.created_at.desc())
        .all()
    )


@router.get("/{booking_id}", response_model=BookingDetailOut)
def booking_detail(booking_id: int, db: Session = Depends(get_db)):
    return _get_booking(db, booking_id)


@router.post("/{booking_id}/accept", response_model=BookingOut)
def accept(booking_id: int, body: ActionBody, db: Session = Depends(get_db)):
    booking = _get_booking(db, booking_id)
    if body.user_id != booking.target_user_id:
        raise HTTPException(status_code=403, detail="Only the person who received the request can accept it")
    if booking.status != "Requested":
        raise HTTPException(status_code=400, detail=f"Cannot accept a booking that is {booking.status}")
    if find_clashes(booking.start_date, booking.end_date, _blocking_for(db, booking.target_user_id, booking.id)):
        raise HTTPException(status_code=409, detail="These dates clash with another accepted or confirmed booking")
    _change_status(db, booking, "Accepted", body.user_id)
    _notify(booking.director_id, "booking_accepted", f"Booking #{booking.id} was accepted")
    return booking


@router.post("/{booking_id}/decline", response_model=BookingOut)
def decline(booking_id: int, body: ActionBody, db: Session = Depends(get_db)):
    booking = _get_booking(db, booking_id)
    if body.user_id != booking.target_user_id:
        raise HTTPException(status_code=403, detail="Only the person who received the request can decline it")
    if booking.status != "Requested":
        raise HTTPException(status_code=400, detail=f"Cannot decline a booking that is {booking.status}")
    _change_status(db, booking, "Declined", body.user_id)
    _notify(booking.director_id, "booking_declined", f"Booking #{booking.id} was declined")
    return booking


@router.post("/{booking_id}/confirm", response_model=BookingOut)
def confirm(booking_id: int, body: ActionBody, db: Session = Depends(get_db)):
    booking = _get_booking(db, booking_id)
    if body.user_id != booking.director_id:
        raise HTTPException(status_code=403, detail="Only the director can confirm a booking")
    if booking.status != "Accepted":
        raise HTTPException(status_code=400, detail="Only an accepted booking can be confirmed")
    if find_clashes(booking.start_date, booking.end_date, _blocking_for(db, booking.target_user_id, booking.id)):
        raise HTTPException(status_code=409, detail="These dates clash with another accepted or confirmed booking")
    _change_status(db, booking, "Confirmed", body.user_id)
    _notify(booking.target_user_id, "booking_confirmed", f"Booking #{booking.id} was confirmed")
    return booking


@router.post("/{booking_id}/cancel", response_model=BookingOut)
def cancel(booking_id: int, body: ActionBody, db: Session = Depends(get_db)):
    booking = _get_booking(db, booking_id)
    if body.user_id not in (booking.director_id, booking.target_user_id):
        raise HTTPException(status_code=403, detail="Only the director or the receiver can cancel")
    if booking.status not in ("Requested", "Accepted", "Confirmed"):
        raise HTTPException(status_code=400, detail=f"Cannot cancel a booking that is {booking.status}")
    _change_status(db, booking, "Cancelled", body.user_id)
    other = booking.target_user_id if body.user_id == booking.director_id else booking.director_id
    _notify(other, "booking_cancelled", f"Booking #{booking.id} was cancelled")
    return booking