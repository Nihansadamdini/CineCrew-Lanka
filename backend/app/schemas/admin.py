from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

RoleName = Literal[
    "director_producer",
    "team_member",
    "talent",
    "service_provider",
    "location_owner",
    "sponsor",
    "admin",
]
CategoryType = Literal["talent", "vendor", "location"]


def clean_category_name(value: str | None) -> str | None:
    if value is None:
        return value
    value = value.strip()
    if len(value) < 2:
        raise ValueError("Name must be at least 2 characters")
    return value


class AdminUserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime

    @classmethod
    def from_user(cls, user) -> "AdminUserResponse":
        return cls(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            role=user.role.name,
            is_active=user.is_active,
            is_verified=user.is_verified,
            created_at=user.created_at,
        )


class UserListResponse(BaseModel):
    items: list[AdminUserResponse]
    total: int
    page: int
    page_size: int


class ChangeRoleRequest(BaseModel):
    role: RoleName


class ChangeStatusRequest(BaseModel):
    is_active: bool


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    type: CategoryType

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        return clean_category_name(v)


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=100)
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str | None) -> str | None:
        return clean_category_name(v)


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    type: str
    is_active: bool