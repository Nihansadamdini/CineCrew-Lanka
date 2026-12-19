from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.models.talent import GenderEnum

class TalentProfileBase(BaseModel):
    stage_name: str = Field(..., min_length=2, max_length=120, examples=["Kasun Perera"])
    gender: GenderEnum
    age_min: int = Field(..., ge=1, le=100, examples=[24])
    age_max: int = Field(..., ge=1, le=100, examples=[32])
    height_cm: Optional[float] = Field(None, ge=50.0, le=250.0, examples=[175.5])
    district: str = Field(...,min_length=2, max_length=60, examples=["Colombo"])
    languages: List[str] = Field(..., min_length=1, examples=[["Sinhala", "English"]])
    skills: List[str] = Field(..., min_length=1, examples=[["Method Acting", "Stunts"]])
    bio: Optional[str] = Field(None, max_length=2000)
    experience_years: int = Field(0, ge=0, le=80)
    past_work: Optional[str] = Field(None, max_length=3000)
    public_email:Optional[EmailStr] = None
    public_phone: Optional[str] = Field(None, max_length=30, examples=["+94771234567"])

    @field_validator("age_max")
    @classmethod
    def check_age_range(cls, v: int, info) -> int:
        if "age_min" in info.data and v < info.data["age_min"]:
            raise ValueError("age_max must be greater than or equal to age_min")
        return v 

class TalentProfileCreate(TalentProfileBase):
    pass

class TalentProfileUpdate(BaseModel):
    stage_name: Optional[str] = Field(None, min_length=2, max_length=120)
    gender: Optional[GenderEnum] = None
    age_min: Optional[int] = Field(None, ge=1, le=100)
    age_max: Optional[int] = Field(None, ge=1, le=100)
    height_cm: Optional[float] = Field(None, ge=50.0, le=250.0)
    district: Optional[str] = Field(None, min_length=2, max_length=60)
    languages: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    bio: Optional[str] = Field(None, max_length=2000)
    experience_years: Optional[int] = Field(None, ge=0, le=80)
    past_work: Optional[str] = Field(None, max_length=3000)
    public_email: Optional[EmailStr] = None
    pubblic_phone: Optional[str] = Field(None, max_length=30)
    is_active: Optional[bool] = None

class PhotoSummary(BaseModel):
    id: int
    file_url: Optional[str] = None
    is_primary: bool
    display_order: int

    class config:
        from_attributes = True

class TalentProfileResponse(TalentProfileBase):
    id: int
    user_id: int
    profile_completion: int
    is_verified: bool
    is_active: bool
    photos: List[PhotoSummary] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True 