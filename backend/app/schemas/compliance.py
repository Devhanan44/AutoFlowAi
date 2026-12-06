from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ComplianceAlertCreate(BaseModel):
    category: Literal[
        "violation",
        "speeding",
        "driver_certification",
        "missing_log",
        "vehicle_recall",
        "inspection",
    ]
    severity: Literal["critical", "warning"] = "warning"
    title: str = Field(min_length=1, max_length=160)
    entity_label: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=2000)


class ComplianceAlertOut(ComplianceAlertCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: Literal["open", "resolved"]
    created_at: datetime
    resolved_at: datetime | None


class ComplianceRenewalCreate(BaseModel):
    category: Literal[
        "inspection",
        "driver_certification",
        "vehicle_safety",
        "license",
        "other",
    ]
    title: str = Field(min_length=1, max_length=160)
    entity_label: str = Field(min_length=1, max_length=160)
    due_date: date
    notes: str = Field(default="", max_length=2000)


class ComplianceRenewalSchedule(BaseModel):
    scheduled_for: date


class ComplianceRenewalOut(ComplianceRenewalCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    scheduled_for: date | None
    completed_at: datetime | None
    status: Literal["upcoming", "scheduled", "overdue", "completed"]
    days_until_due: int


class TrainingAssignmentCreate(BaseModel):
    course_key: str = Field(min_length=1, max_length=48)
    driver_name: str = Field(min_length=1, max_length=120)
    due_date: date


class TrainingAssignmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    course_key: str
    course_title: str
    driver_name: str
    due_date: date
    status: Literal["assigned", "completed"]
    assigned_by: str
    created_at: datetime
    completed_at: datetime | None


class TrainingCourseOut(BaseModel):
    key: str
    title: str
    completed_count: int
    assigned_count: int
    completion_percent: int


class ComplianceAlertSummary(BaseModel):
    outstanding_violations: int
    pending_inspections: int
    speeding_incidents: int
    overdue_driver_certifications: int
    missing_logs: int
    vehicle_recalls: int


class SafetyTrendPoint(BaseModel):
    date: datetime
    score: int


class ComplianceOverview(BaseModel):
    safety_score: int
    driver_rating: float
    last_audit_at: datetime | None
    trend: list[SafetyTrendPoint]
    alert_summary: ComplianceAlertSummary
    renewals: list[ComplianceRenewalOut]
    training_courses: list[TrainingCourseOut]
    last_synced_at: datetime


class ComplianceAuditCreate(BaseModel):
    notes: str = Field(default="", max_length=2000)


class ComplianceAuditOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    audited_by: str
    notes: str
    audited_at: datetime
