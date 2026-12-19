from datetime import date
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict


class SlotCreate(BaseModel):
    user_id: int
    start_date: date
    end_date: date
    slot_type: Literal["available", "blocked"] = "available"
    note: Optional[str] = None


class SlotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    start_date: date
    end_date: date
    slot_type: str
    note: Optional[str] = None


class BookedRange(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    start_date: date
    end_date: date
    status: str


class AvailabilityOut(BaseModel):
    user_id: int
    slots: List[SlotOut]
    booked: List[BookedRange]


class AvailabilityCheckOut(BaseModel):
    user_id: int
    start_date: date
    end_date: date
    has_clash: bool
    clashing_bookings: List[BookedRange]