from datetime import date, datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict


class BookingCreate(BaseModel):
    production_id: int
    director_id: int
    target_user_id: int
    target_type: Literal["talent", "vendor", "location"]
    start_date: date
    end_date: date
    details: Optional[str] = None


class ActionBody(BaseModel):
    user_id: int  # the person doing the action (temporary until login is ready)


class HistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    old_status: Optional[str] = None
    new_status: str
    changed_by: int
    changed_at: Optional[datetime] = None


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    production_id: int
    director_id: int
    target_user_id: int
    target_type: str
    start_date: date
    end_date: date
    details: Optional[str] = None
    status: str
    created_at: Optional[datetime] = None


class BookingCreateOut(BookingOut):
    clash_warning: bool = False
    clashing_booking_ids: List[int] = []


class BookingDetailOut(BookingOut):
    history: List[HistoryOut] = []