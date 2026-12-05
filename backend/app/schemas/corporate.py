from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.booking import Booking


class CorporateContractCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=200)
    ntn_number: str = Field(min_length=1, max_length=32)
    contact_user_id: int = Field(gt=0)
    monthly_km_limit: int = Field(gt=0)
    extra_km_rate: Decimal = Field(ge=0, max_digits=12, decimal_places=2)


class CorporateContractOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_name: str
    ntn_number: str
    contact_user_id: int
    monthly_km_limit: int
    extra_km_rate: Decimal
    is_active: bool


class CorporateContractSummary(BaseModel):
    contract: CorporateContractOut
    bookings: list[Booking]
    month_start: date
    month_end: date
    monthly_distance_km: int
    overage_km: int
    unmeasured_trips: int
    monthly_rental_total_pkr: Decimal
    overage_charge_pkr: Decimal
    total_monthly_bill_pkr: Decimal
