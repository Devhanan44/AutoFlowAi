from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

VehicleStatus = Literal["available", "maintenance", "on_trip", "inactive"]


class VehicleCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    brand: str = Field(min_length=1, max_length=80)
    model_year: int = Field(ge=1886, le=2100)
    plate_number: str = Field(min_length=1, max_length=32)
    chassis_no: str = Field(min_length=1, max_length=64)
    category: str = Field(min_length=1, max_length=64)
    seats: int = Field(default=5, gt=0)
    transmission: str = Field(default="Automatic", max_length=32)
    base_rate_per_day: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    image_url: str | None = Field(default=None, max_length=2048)
    model_3d_url: str | None = Field(default=None, max_length=2048)
    status: VehicleStatus = "available"
    current_mileage: int = Field(default=0, ge=0)
    location: str | None = Field(default=None, max_length=255)
    operator_name: str | None = Field(default=None, max_length=120)
    last_service_date: date | None = None
    next_service_due: date | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)


class VehicleUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    brand: str | None = Field(default=None, min_length=1, max_length=80)
    model_year: int | None = Field(default=None, ge=1886, le=2100)
    plate_number: str | None = Field(default=None, min_length=1, max_length=32)
    chassis_no: str | None = Field(default=None, min_length=1, max_length=64)
    category: str | None = Field(default=None, min_length=1, max_length=64)
    seats: int | None = Field(default=None, gt=0)
    transmission: str | None = Field(default=None, max_length=32)
    base_rate_per_day: Decimal | None = Field(
        default=None, gt=0, max_digits=12, decimal_places=2
    )
    dynamic_rate_multiplier: Decimal | None = Field(
        default=None, gt=0, max_digits=6, decimal_places=3
    )
    status: VehicleStatus | None = None
    current_mileage: int | None = Field(default=None, ge=0)
    location: str | None = Field(default=None, max_length=255)
    operator_name: str | None = Field(default=None, max_length=120)
    last_service_date: date | None = None
    next_service_due: date | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)


__all__ = ["VehicleCreate", "VehicleUpdate"]
