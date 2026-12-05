from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator

BookingStatus = Literal["pending", "approved", "on_trip", "completed", "cancelled"]


class BookingCreate(BaseModel):
    vehicle_id: int = Field(gt=0)
    pickup_date: date
    return_date: date
    destination: str = Field(min_length=1, max_length=255)
    with_driver: bool = False
    corporate_contract_id: int | None = None

    @model_validator(mode="after")
    def validate_date_range(self) -> "BookingCreate":
        if self.return_date <= self.pickup_date:
            raise ValueError("return_date must be after pickup_date")
        return self


class BookingStatusUpdate(BaseModel):
    status: BookingStatus
    driver_id: int | None = Field(default=None, gt=0)
    start_odometer_km: int | None = Field(default=None, ge=0)
    end_odometer_km: int | None = Field(default=None, ge=0)


__all__ = ["BookingCreate", "BookingStatusUpdate"]
