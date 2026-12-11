from datetime import date, datetime, timezone

from sqlmodel import Field, SQLModel


class ScheduledReport(SQLModel, table=True):
    __tablename__ = "scheduled_reports"

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(min_length=1, max_length=160)
    report_type: str = Field(min_length=1, max_length=80)
    frequency: str = Field(min_length=1, max_length=64)
    export_format: str = Field(default="PDF", max_length=8)
    recipient_email: str = Field(min_length=3, max_length=255)
    next_run_date: date
    active: bool = Field(default=True, index=True)
    created_by_user_id: int | None = Field(default=None, foreign_key="users.id")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
