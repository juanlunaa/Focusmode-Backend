from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    created_at: datetime


class RestrictionBase(BaseModel):
    app_key: str = Field(min_length=1, max_length=255)
    app_name: str = Field(min_length=1, max_length=120)
    platform: Literal["android", "ios"]
    minutes_limit: int = Field(gt=0, le=1440)
    started_at: datetime | None = None

    @field_validator("platform", mode="before")
    @classmethod
    def normalize_platform(cls, value: str) -> str:
        return value.lower().strip()


class RestrictionCreate(RestrictionBase):
    pass


class RestrictionPatch(BaseModel):
    app_name: str | None = Field(default=None, min_length=1, max_length=120)
    platform: Literal["android", "ios"] | None = None
    minutes_limit: int | None = Field(default=None, gt=0, le=1440)
    started_at: datetime | None = None

    @field_validator("platform", mode="before")
    @classmethod
    def normalize_platform(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.lower().strip()


class RestrictionOut(RestrictionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime


class RestrictionSyncRequest(BaseModel):
    restrictions: list[RestrictionCreate]


class WeeklyStatItem(BaseModel):
    app_key: str
    app_name: str
    total_minutes: int
    percentage: float


class WeeklyStatsOut(BaseModel):
    week_total_minutes: int
    items: list[WeeklyStatItem]
