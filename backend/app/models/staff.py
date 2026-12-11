from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import JSON, Column, UniqueConstraint
from sqlmodel import Field, SQLModel


class StaffMember(SQLModel, table=True):
    __tablename__ = "staff_members"

    id: int | None = Field(default=None, primary_key=True)
    employee_no: str = Field(index=True, unique=True, max_length=32)
    full_name: str = Field(min_length=1, max_length=150)
    email: str | None = Field(default=None, max_length=255)
    phone: str = Field(default="", max_length=32)
    role_type: str = Field(index=True, max_length=32)
    status: str = Field(default="off-duty", index=True, max_length=32)
    shift_name: str = Field(default="Morning", max_length=48)
    shift_start: str = Field(default="06:00", max_length=8)
    shift_end: str = Field(default="14:00", max_length=8)
    vehicle_id: int | None = Field(default=None, foreign_key="vehicles.id")
    trip_id: int | None = Field(default=None)
    base_salary_pkr: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=12, decimal_places=2)
    trip_bonus_pkr: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=10, decimal_places=2)
    active: bool = Field(default=True, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class VehicleInspection(SQLModel, table=True):
    __tablename__ = "vehicle_inspections"

    id: int | None = Field(default=None, primary_key=True)
    staff_id: int = Field(foreign_key="staff_members.id", index=True)
    vehicle_id: int = Field(foreign_key="vehicles.id", index=True)
    inspection_type: str = Field(max_length=16, index=True)
    front_condition: str = Field(min_length=1, max_length=300)
    rear_condition: str = Field(min_length=1, max_length=300)
    left_condition: str = Field(min_length=1, max_length=300)
    right_condition: str = Field(min_length=1, max_length=300)
    odometer_km: int = Field(ge=0)
    fuel_percent: int = Field(ge=0, le=100)
    condition_notes: str = Field(default="", max_length=2000)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)


class SparePart(SQLModel, table=True):
    __tablename__ = "workshop_spare_parts"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(min_length=1, max_length=120)
    sku: str = Field(unique=True, index=True, max_length=48)
    category: str = Field(default="Other", max_length=48)
    quantity: int = Field(default=0, ge=0)
    low_stock_threshold: int = Field(default=5, ge=0)
    unit_cost_pkr: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=12, decimal_places=2)


class SparePartDeduction(SQLModel, table=True):
    __tablename__ = "workshop_spare_part_deductions"

    id: int | None = Field(default=None, primary_key=True)
    part_id: int = Field(foreign_key="workshop_spare_parts.id", index=True)
    vehicle_id: int | None = Field(default=None, foreign_key="vehicles.id", index=True)
    quantity: int = Field(gt=0)
    unit_cost_pkr: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    reason: str = Field(default="Manual stock issue", max_length=300)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)


class MaintenanceLog(SQLModel, table=True):
    __tablename__ = "workshop_maintenance_logs"

    id: int | None = Field(default=None, primary_key=True)
    staff_id: int = Field(foreign_key="staff_members.id", index=True)
    vehicle_id: int = Field(foreign_key="vehicles.id", index=True)
    description: str = Field(min_length=1, max_length=2000)
    mileage_km: int | None = Field(default=None, ge=0)
    cost_pkr: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=12, decimal_places=2)
    maintenance_status: str = Field(default="in_workshop", index=True, max_length=24)
    parts_used: list[dict[str, int]] = Field(default_factory=list, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)


class PayrollRecord(SQLModel, table=True):
    __tablename__ = "staff_payroll_records"
    __table_args__ = (UniqueConstraint("staff_id", "month", name="uq_staff_payroll_month"),)

    id: int | None = Field(default=None, primary_key=True)
    staff_id: int = Field(foreign_key="staff_members.id", index=True)
    month: str = Field(index=True, max_length=7)
    base_pay_pkr: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    trip_bonus_pkr: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    completed_trips: int = Field(default=0, ge=0)
    pdf_url: str = Field(max_length=512)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
