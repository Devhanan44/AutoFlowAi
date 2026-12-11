from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlmodel import select

from app.api.deps import AdminOrStaff, SessionDep
from app.models.reports import ScheduledReport
from app.schemas.reports import (
    DateRangeKey,
    ExportFormatType,
    ReportsOverviewOut,
    ScheduledReportCreate,
    ScheduledReportOut,
)
from app.services.reports_service import (
    build_reports_overview,
    generate_report_csv,
    generate_report_pdf,
)

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/overview", response_model=ReportsOverviewOut)
def get_reports_overview(
    session: SessionDep,
    _: AdminOrStaff,
    range: DateRangeKey = Query(default="30d"),
) -> ReportsOverviewOut:
    return build_reports_overview(session, range)


@router.get("/export")
def export_report(
    session: SessionDep,
    _: AdminOrStaff,
    report_id: str = Query(default="full-report"),
    format: ExportFormatType = Query(default="PDF"),
    range: DateRangeKey = Query(default="30d"),
    sections: str | None = Query(default=None),
    filename: str | None = Query(default=None),
) -> Response:
    overview = build_reports_overview(session, range)
    section_list = (
        [item.strip() for item in sections.split(",") if item.strip()]
        if sections
        else None
    )
    safe_prefix = (filename or f"autoflow-{report_id}").strip()
    safe_prefix = "".join(c if c.isalnum() or c in "-_" else "-" for c in safe_prefix) or "autoflow-report"

    if format == "CSV":
        payload = generate_report_csv(overview, report_id, section_list)
        return Response(
            content=payload,
            media_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": f'attachment; filename="{safe_prefix}-{range}.csv"'
            },
        )

    payload = generate_report_pdf(overview, report_id, section_list)
    return Response(
        content=payload,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{safe_prefix}-{range}.pdf"'
        },
    )


@router.get("/schedules", response_model=list[ScheduledReportOut])
def list_scheduled_reports(
    session: SessionDep,
    _: AdminOrStaff,
) -> list[ScheduledReport]:
    return list(
        session.exec(
            select(ScheduledReport).order_by(ScheduledReport.created_at.desc())
        ).all()
    )


@router.post(
    "/schedules",
    response_model=ScheduledReportOut,
    status_code=status.HTTP_201_CREATED,
)
def create_scheduled_report(
    payload: ScheduledReportCreate,
    session: SessionDep,
    current_user: AdminOrStaff,
) -> ScheduledReport:
    record = ScheduledReport(
        title=payload.title.strip(),
        report_type=payload.report_type.strip(),
        frequency=payload.frequency.strip(),
        export_format=payload.export_format,
        recipient_email=payload.recipient_email.strip(),
        next_run_date=payload.next_run_date,
        active=True,
        created_by_user_id=current_user.id,
    )
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


@router.patch("/schedules/{schedule_id}/toggle", response_model=ScheduledReportOut)
def toggle_scheduled_report(
    schedule_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> ScheduledReport:
    record = session.get(ScheduledReport, schedule_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scheduled report not found",
        )
    record.active = not record.active
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


@router.delete("/schedules/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scheduled_report(
    schedule_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> Response:
    record = session.get(ScheduledReport, schedule_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scheduled report not found",
        )
    session.delete(record)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
