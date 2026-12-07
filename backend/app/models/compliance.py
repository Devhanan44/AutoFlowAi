from datetime import date, datetime, timezone

from sqlmodel import Field, SQLModel


class SafetyAlert(SQLModel, table=True):
    __tablename__ = "compliance_alerts"

    id: int | None = Field(default=None, primary_key=True)
    category: str = Field(index=True, max_length=32)
    severity: str = Field(max_length=16)
    title: str = Field(min_length=1, max_length=160)
    entity_label: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=2000)
    status: str = Field(default="open", index=True, max_length=16)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        index=True,
    )
    resolved_at: datetime | None = None


class ComplianceRenewal(SQLModel, table=True):
    __tablename__ = "compliance_renewals"

    id: int | None = Field(default=None, primary_key=True)
    category: str = Field(index=True, max_length=32)
    title: str = Field(min_length=1, max_length=160)
    entity_label: str = Field(min_length=1, max_length=160)
    due_date: date = Field(index=True)
    scheduled_for: date | None = None
    completed_at: datetime | None = None
    notes: str = Field(default="", max_length=2000)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class TrainingAssignment(SQLModel, table=True):
    __tablename__ = "compliance_training_assignments"

    id: int | None = Field(default=None, primary_key=True)
    course_key: str = Field(index=True, max_length=48)
    driver_name: str = Field(min_length=1, max_length=120, index=True)
    due_date: date
    status: str = Field(default="assigned", index=True, max_length=16)
    assigned_by: str = Field(min_length=1, max_length=120)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None


class SafetyScoreSnapshot(SQLModel, table=True):
    __tablename__ = "compliance_safety_snapshots"

    id: int | None = Field(default=None, primary_key=True)
    score: int = Field(ge=0, le=100)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        index=True,
    )


class ComplianceAudit(SQLModel, table=True):
    __tablename__ = "compliance_audits"

    id: int | None = Field(default=None, primary_key=True)
    audited_by: str = Field(min_length=1, max_length=120)
    notes: str = Field(default="", max_length=2000)
    audited_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)
