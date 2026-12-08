from datetime import date

from pydantic import BaseModel, Field


class FleetAssetCreate(BaseModel):
    asset_code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=64)
    make: str | None = Field(default=None, max_length=80)
    model: str | None = Field(default=None, max_length=80)
    status: str = Field(default="operational", max_length=32)
    location: str | None = Field(default=None, max_length=255)
    assigned_to: str | None = Field(default=None, max_length=120)
    last_service_date: date | None = None
    next_service_due: date | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)


class FleetAssetUpdate(BaseModel):
    asset_code: str | None = Field(default=None, min_length=1, max_length=32)
    name: str | None = Field(default=None, min_length=1, max_length=120)
    category: str | None = Field(default=None, min_length=1, max_length=64)
    make: str | None = Field(default=None, max_length=80)
    model: str | None = Field(default=None, max_length=80)
    status: str | None = Field(default=None, max_length=32)
    location: str | None = Field(default=None, max_length=255)
    assigned_to: str | None = Field(default=None, max_length=120)
    last_service_date: date | None = None
    next_service_due: date | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
