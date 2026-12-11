from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

StaffRole = Literal["driver", "mechanic", "dispatcher", "workshop"]
DutyStatus = Literal["on-duty", "off-duty", "on-trip", "in-workshop", "on-leave", "available"]
PartCategory = Literal["Lubricants", "Braking", "Filters", "Tyres", "Electrical", "Other"]


class StaffCreate(BaseModel):
    employee_no: str = Field(min_length=1, max_length=32)
    full_name: str = Field(min_length=1, max_length=150)
    email: str | None = Field(default=None, max_length=255)
    phone: str = Field(default="", max_length=32)
    role_type: StaffRole
    status: DutyStatus = "off-duty"
    shift_name: str = Field(default="Morning", max_length=48)
    shift_start: str = Field(default="06:00", max_length=8)
    shift_end: str = Field(default="14:00", max_length=8)
    vehicle_id: int | None = Field(default=None, gt=0)
    trip_id: int | None = Field(default=None, gt=0)
    base_salary_pkr: Decimal = Field(default=Decimal("0.00"), ge=0)
    trip_bonus_pkr: Decimal = Field(default=Decimal("0.00"), ge=0)

    @field_validator("employee_no", "full_name")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value


class StaffUpdate(BaseModel):
    employee_no: str | None = Field(default=None, min_length=1, max_length=32)
    full_name: str | None = Field(default=None, min_length=1, max_length=150)
    email: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=32)
    role_type: StaffRole | None = None
    shift_name: str | None = Field(default=None, max_length=48)
    shift_start: str | None = Field(default=None, max_length=8)
    shift_end: str | None = Field(default=None, max_length=8)
    base_salary_pkr: Decimal | None = Field(default=None, ge=0)
    trip_bonus_pkr: Decimal | None = Field(default=None, ge=0)
    active: bool | None = None


class StaffOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_no: str
    full_name: str
    email: str | None
    phone: str
    role_type: StaffRole
    status: DutyStatus
    shift_name: str
    shift_start: str
    shift_end: str
    vehicle_id: int | None
    trip_id: int | None
    base_salary_pkr: Decimal
    trip_bonus_pkr: Decimal
    active: bool
    created_at: datetime


class DutyUpdate(BaseModel):
    status: DutyStatus
    vehicle_id: int | None = Field(default=None, gt=0)
    trip_id: int | None = Field(default=None, gt=0)


class VehicleInspectionCreate(BaseModel):
    staff_id: int = Field(gt=0)
    vehicle_id: int = Field(gt=0)
    inspection_type: Literal["pickup", "return"]
    front_condition: str = Field(min_length=1, max_length=300)
    rear_condition: str = Field(min_length=1, max_length=300)
    left_condition: str = Field(min_length=1, max_length=300)
    right_condition: str = Field(min_length=1, max_length=300)
    odometer_km: int = Field(ge=0)
    fuel_percent: int = Field(ge=0, le=100)
    condition_notes: str = Field(default="", max_length=2000)


class PartCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    sku: str = Field(min_length=1, max_length=48)
    category: PartCategory = "Other"
    quantity: int = Field(default=0, ge=0)
    low_stock_threshold: int = Field(default=5, ge=0)
    unit_cost_pkr: Decimal = Field(default=Decimal("0.00"), ge=0)

    @field_validator("name", "sku")
    @classmethod
    def strip_part_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value


class PartUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    sku: str = Field(min_length=1, max_length=48)
    category: PartCategory
    quantity: int = Field(ge=0)
    low_stock_threshold: int = Field(ge=0)
    unit_cost_pkr: Decimal = Field(ge=0)

    @field_validator("name", "sku")
    @classmethod
    def strip_part_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value


class PartUsage(BaseModel):
    part_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class MaintenanceLogCreate(BaseModel):
    staff_id: int = Field(gt=0)
    vehicle_id: int = Field(gt=0)
    description: str = Field(min_length=1, max_length=2000)
    mileage_km: int | None = Field(default=None, ge=0)
    cost_pkr: Decimal = Field(default=Decimal("0.00"), ge=0)
    maintenance_status: Literal["in_workshop", "completed"] = "in_workshop"
    parts_used: list[PartUsage] = Field(default_factory=list)


class PayrollCreate(BaseModel):
    employee_id: int = Field(gt=0)
    month: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")

    @field_validator("month")
    @classmethod
    def valid_calendar_month(cls, month: str) -> str:
        try:
            date.fromisoformat(f"{month}-01")
        except ValueError:
            raise ValueError("Payroll month must be a valid calendar month") from None
        return month


class PayrollOut(BaseModel):
    id: int
    employee_id: int
    employee_name: str
    month: str
    base_pay_pkr: Decimal
    trip_bonus_pkr: Decimal
    completed_trips: int
    gross_pay_pkr: Decimal
    status: Literal["generated"]
    pdf_url: str
    created_at: datetime

