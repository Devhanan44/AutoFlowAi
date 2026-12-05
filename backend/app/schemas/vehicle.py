from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

VehicleStatus = Literal["available", "maintenance", "on_trip"]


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


class VehicleUpdate(BaseModel):
    base_rate_per_day: Decimal | None = Field(
        default=None, gt=0, max_digits=12, decimal_places=2
    )
    dynamic_rate_multiplier: Decimal | None = Field(
        default=None, gt=0, max_digits=6, decimal_places=3
    )
    status: VehicleStatus | None = None
    current_mileage: int | None = Field(default=None, ge=0)


__all__ = ["VehicleCreate", "VehicleUpdate"]
