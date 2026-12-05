from decimal import Decimal
from typing import Literal

from sqlmodel import Field, SQLModel

VehicleStatus = Literal["available", "maintenance", "on_trip"]


class Vehicle(SQLModel, table=True):
    __tablename__ = "vehicles"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(min_length=1, max_length=120)
    brand: str = Field(min_length=1, max_length=80)
    model_year: int = Field(ge=1886, le=2100)
    plate_number: str = Field(index=True, unique=True, max_length=32)
    chassis_no: str = Field(index=True, unique=True, max_length=64)
    category: str = Field(index=True, max_length=64)
    seats: int = Field(default=5, gt=0)
    transmission: str = Field(default="Automatic", max_length=32)
    base_rate_per_day: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    image_url: str | None = Field(default=None, max_length=2048)
    model_3d_url: str | None = Field(default=None, max_length=2048)
    dynamic_rate_multiplier: Decimal = Field(
        default=Decimal("1.000"),
        gt=0,
        max_digits=6,
        decimal_places=3,
    )
    status: str = Field(default="available", index=True, max_length=32)
    current_mileage: int = Field(default=0, ge=0)
