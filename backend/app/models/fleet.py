from datetime import date
from decimal import Decimal
from typing import Literal

from sqlmodel import Field, SQLModel

VehicleStatus = Literal["available", "maintenance", "on_trip", "inactive"]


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
    location: str | None = Field(default=None, max_length=255)
    operator_name: str | None = Field(default=None, max_length=120)
    last_service_date: date | None = Field(default=None)
    next_service_due: date | None = Field(default=None)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    immobilized: bool = Field(default=False)


class FleetAsset(SQLModel, table=True):
    __tablename__ = "fleet_assets"

    id: int | None = Field(default=None, primary_key=True)
    asset_code: str = Field(index=True, unique=True, max_length=32)
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=64)
    make: str | None = Field(default=None, max_length=80)
    model: str | None = Field(default=None, max_length=80)
    status: str = Field(default="operational", index=True, max_length=32)
    location: str | None = Field(default=None, max_length=255)
    assigned_to: str | None = Field(default=None, max_length=120)
    last_service_date: date | None = Field(default=None)
    next_service_due: date | None = Field(default=None)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
