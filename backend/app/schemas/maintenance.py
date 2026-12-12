from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

MaintenanceCategory = Literal[
    "Engine",
    "Brakes",
    "AC",
    "Tyres",
    "Suspension",
    "Electrical",
    "Inspection",
    "Other",
]
MaintenancePriority = Literal["low", "medium", "high", "critical"]
MaintenanceStatus = Literal[
    "scheduled",
    "in_progress",
    "awaiting_parts",
    "completed",
    "cancelled",
]


class MaintenanceWorkOrderCreate(BaseModel):
    vehicle_id: int = Field(gt=0)
    category: MaintenanceCategory
    service_type: str = Field(min_length=1, max_length=120)
    priority: MaintenancePriority = "medium"
    assigned_mechanic_id: int | None = Field(default=None, gt=0)
    status: MaintenanceStatus = "scheduled"
    description: str = Field(min_length=1, max_length=2000)
    odometer_km: int | None = Field(default=None, ge=0)
    scheduled_at: datetime | None = None
    estimated_cost_pkr: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)

    @field_validator("service_type", "description")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value

    @model_validator(mode="after")
    def require_schedule_date(self):
        if self.status == "scheduled" and self.scheduled_at is None:
            raise ValueError("A scheduled date and time are required for scheduled work orders")
        return self


class MaintenanceWorkOrderUpdate(BaseModel):
    status: MaintenanceStatus | None = None
    priority: MaintenancePriority | None = None
    assigned_mechanic_id: int | None = Field(default=None, gt=0)
    scheduled_at: datetime | None = None
    estimated_cost_pkr: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    actual_cost_pkr: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)


class MaintenanceWorkOrderOut(BaseModel):
    id: int
    work_order_code: str
    vehicle_id: int
    vehicle_name: str
    vehicle_plate: str
    vehicle_category: str
    category: MaintenanceCategory
    service_type: str
    priority: MaintenancePriority
    assigned_mechanic_id: int | None
    assigned_mechanic_name: str | None
    status: MaintenanceStatus
    description: str
    odometer_km: int | None
    scheduled_at: datetime | None
    estimated_cost_pkr: Decimal | None
    actual_cost_pkr: Decimal | None
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None
