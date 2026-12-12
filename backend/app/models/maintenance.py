from datetime import datetime, timezone
from decimal import Decimal

from sqlmodel import Field, SQLModel


class MaintenanceWorkOrder(SQLModel, table=True):
    __tablename__ = "maintenance_work_orders"

    id: int | None = Field(default=None, primary_key=True)
    work_order_code: str | None = Field(default=None, unique=True, index=True, max_length=24)
    vehicle_id: int = Field(foreign_key="vehicles.id", index=True)
    category: str = Field(index=True, max_length=48)
    service_type: str = Field(max_length=120)
    priority: str = Field(default="medium", index=True, max_length=16)
    assigned_mechanic_id: int | None = Field(
        default=None,
        foreign_key="staff_members.id",
        index=True,
    )
    status: str = Field(default="scheduled", index=True, max_length=24)
    description: str = Field(max_length=2000)
    odometer_km: int | None = Field(default=None, ge=0)
    scheduled_at: datetime | None = Field(default=None, index=True)
    estimated_cost_pkr: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )
    actual_cost_pkr: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = Field(default=None, index=True)
