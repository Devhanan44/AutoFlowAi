from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

BookingStatus = Literal["pending", "approved", "on_trip", "completed", "cancelled"]


class BookingDashboardRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_code: str
    user_id: int
    vehicle_id: int
    pickup_date: date
    return_date: date
    destination: str
    with_driver: bool
    corporate_contract_id: int | None
    driver_id: int | None
    status: str
    daily_rate: Decimal
    total_price: Decimal
    security_deposit: Decimal
    mtag_amount: Decimal | None
    challan_amount: Decimal | None
    charge_reference: str | None
    contract_pdf_url: str | None
    start_odometer_km: int | None
    end_odometer_km: int | None
    customer_name: str
    customer_type: str
    vehicle_name: str
    kyc_status: str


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


class TollChallanUpdate(BaseModel):
    mtag_amount_pkr: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    challan_amount_pkr: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    reference: str | None = Field(default=None, max_length=255)


__all__ = [
    "BookingCreate",
    "BookingDashboardRead",
    "BookingStatusUpdate",
    "TollChallanUpdate",
]
