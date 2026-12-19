from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.models.talent import PhotoEntityType

class PhotoResponse(BaseModel):
    id: int
    uploaded_by: int
    entity_type: PhotoEntityType
    entity_id: int
    file_url: str
    file_name: str
    mime_type: str
    file_size_bytes: int
    caption: Optional[str] = None
    is_primary: bool
    display_order: int
    created_at: datetime

    class Config:
        from_attributes = True