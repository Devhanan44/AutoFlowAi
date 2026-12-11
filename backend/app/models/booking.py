from datetime import date
from decimal import Decimal
from typing import Literal

from sqlmodel import Field, SQLModel

BookingStatus = Literal["pending", "approved", "on_trip", "completed", "cancelled"]


class Booking(SQLModel, table=True):
    __tablename__ = "bookings"

    id: int | None = Field(default=None, primary_key=True)
    booking_code: str = Field(index=True, unique=True, max_length=9)
    user_id: int = Field(foreign_key="users.id", index=True)
    vehicle_id: int = Field(foreign_key="vehicles.id", index=True)
    pickup_date: date
    return_date: date
    destination: str = Field(min_length=1, max_length=255)
    with_driver: bool = Field(default=False)
    corporate_contract_id: int | None = Field(
        default=None,
        foreign_key="corporate_contracts.id",
        index=True,
    )
    driver_id: int | None = Field(default=None)
    status: str = Field(default="pending", index=True, max_length=32)
    daily_rate: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    total_price: Decimal = Field(ge=0, max_digits=14, decimal_places=2)
    security_deposit: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    mtag_amount: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    challan_amount: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    charge_reference: str | None = Field(default=None, max_length=255)
    contract_pdf_url: str | None = Field(default=None, max_length=512)
    start_odometer_km: int | None = Field(default=None, ge=0)
    end_odometer_km: int | None = Field(default=None, ge=0)
