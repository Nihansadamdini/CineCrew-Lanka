from typing import Literal

from pydantic import BaseModel, Field, field_validator

ContactVisibility = Literal["public", "after_booking", "hidden"]


class UpdateProfileRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        return v.strip()


class PrivacyUpdate(BaseModel):
    contact_visibility: ContactVisibility


class PrivacyResponse(BaseModel):
    contact_visibility: ContactVisibility


class DeleteAccountRequest(BaseModel):
    password: str