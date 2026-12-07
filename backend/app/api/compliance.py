from datetime import date, datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, HTTPException, status
from sqlmodel import Session, select

from app.api.deps import AdminOrStaff, SessionDep
from app.models.compliance import (
    ComplianceAudit,
    ComplianceRenewal,
    SafetyAlert,
    SafetyScoreSnapshot,
    TrainingAssignment,
)
from app.schemas.compliance import (
    ComplianceAlertCreate,
    ComplianceAlertOut,
    ComplianceAlertSummary,
    ComplianceAuditCreate,
    ComplianceAuditOut,
    ComplianceOverview,
    ComplianceRenewalCreate,
    ComplianceRenewalOut,
    ComplianceRenewalSchedule,
    SafetyTrendPoint,
    TrainingAssignmentCreate,
    TrainingAssignmentOut,
    TrainingCourseOut,
)

router = APIRouter(prefix="/compliance", tags=["compliance"])

COURSES = {
    "defensive-driving": "Defensive Driving",
    "eld-compliance": "ELD Compliance",
    "hazmat-safety": "Hazmat Safety",
    "vehicle-pre-trip": "Vehicle Pre-Trip",
}
ALERT_SCORE_PENALTIES = {"critical": 5, "warning": 2}


def _renewal_out(renewal: ComplianceRenewal) -> ComplianceRenewalOut:
    today = date.today()
    days_until_due = (renewal.due_date - today).days
    if renewal.completed_at is not None:
        renewal_status = "completed"
    elif renewal.scheduled_for is not None:
        renewal_status = "scheduled"
    elif days_until_due < 0:
        renewal_status = "overdue"
    else:
        renewal_status = "upcoming"
    return ComplianceRenewalOut.model_validate(
        {
            **renewal.model_dump(),
            "status": renewal_status,
            "days_until_due": days_until_due,
        }
    )


def _course_counts(session: Session) -> list[TrainingCourseOut]:
    assignments = list(session.exec(select(TrainingAssignment)).all())
    courses = []
    for key, title in COURSES.items():
        course_assignments = [item for item in assignments if item.course_key == key]
        assigned_count = len(course_assignments)
        completed_count = sum(item.status == "completed" for item in course_assignments)
        courses.append(
            TrainingCourseOut(
                key=key,
                title=title,
                completed_count=completed_count,
                assigned_count=assigned_count,
                completion_percent=(
                    round(completed_count / assigned_count * 100)
                    if assigned_count
                    else 0
                ),
            )
        )
    return courses


def _current_safety_score(session: Session) -> int:
    alerts = list(
        session.exec(select(SafetyAlert).where(SafetyAlert.status == "open")).all()
    )
    overdue_renewals = list(
        session.exec(
            select(ComplianceRenewal).where(
                ComplianceRenewal.due_date < date.today(),
                ComplianceRenewal.completed_at.is_(None),
            )
        ).all()
    )
    penalty = sum(ALERT_SCORE_PENALTIES[alert.severity] for alert in alerts)
    penalty += len(overdue_renewals) * 2
    return max(0, 100 - penalty)


def _add_score_snapshot(session: Session, score: int) -> None:
    latest = session.exec(
        select(SafetyScoreSnapshot)
        .order_by(SafetyScoreSnapshot.created_at.desc())
        .limit(1)
    ).first()
    if latest is None or latest.score != score:
        session.add(SafetyScoreSnapshot(score=score))


def _alert_or_404(session: Session, alert_id: int) -> SafetyAlert:
    alert = session.get(SafetyAlert, alert_id)
    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Compliance alert not found",
        )
    return alert


def _renewal_or_404(session: Session, renewal_id: int) -> ComplianceRenewal:
    renewal = session.get(ComplianceRenewal, renewal_id)
    if renewal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Compliance renewal not found",
        )
    return renewal


@router.get("/overview", response_model=ComplianceOverview)
def get_overview(session: SessionDep, _: AdminOrStaff) -> ComplianceOverview:
    score = _current_safety_score(session)
    _add_score_snapshot(session, score)
    session.commit()

    alerts = list(session.exec(select(SafetyAlert)).all())
    open_alerts = [alert for alert in alerts if alert.status == "open"]
    renewals = list(
        session.exec(
            select(ComplianceRenewal).order_by(ComplianceRenewal.due_date)
        ).all()
    )
    today = date.today()
    pending_renewals = [
        renewal for renewal in renewals if renewal.completed_at is None
    ]
    overdue_certifications = sum(
        renewal.category == "driver_certification" and renewal.due_date < today
        for renewal in pending_renewals
    )
    latest_audit = session.exec(
        select(ComplianceAudit)
        .order_by(ComplianceAudit.audited_at.desc())
        .limit(1)
    ).first()
    trend_start = datetime.now(timezone.utc) - timedelta(days=90)
    snapshots = session.exec(
        select(SafetyScoreSnapshot)
        .where(SafetyScoreSnapshot.created_at >= trend_start)
        .order_by(SafetyScoreSnapshot.created_at)
    ).all()

    summary = ComplianceAlertSummary(
        outstanding_violations=sum(
            alert.category in {"violation", "speeding"} for alert in open_alerts
        ),
        pending_inspections=sum(
            renewal.category == "inspection" for renewal in pending_renewals
        ),
        speeding_incidents=sum(alert.category == "speeding" for alert in open_alerts),
        overdue_driver_certifications=overdue_certifications,
        missing_logs=sum(alert.category == "missing_log" for alert in open_alerts),
        vehicle_recalls=sum(alert.category == "vehicle_recall" for alert in open_alerts),
    )
    return ComplianceOverview(
        safety_score=score,
        driver_rating=round(score / 20, 1),
        last_audit_at=latest_audit.audited_at if latest_audit else None,
        trend=[
            SafetyTrendPoint(date=item.created_at, score=item.score)
            for item in snapshots
        ],
        alert_summary=summary,
        renewals=[_renewal_out(renewal) for renewal in renewals],
        training_courses=_course_counts(session),
        last_synced_at=datetime.now(timezone.utc),
    )


@router.get("/alerts", response_model=list[ComplianceAlertOut])
def list_alerts(
    session: SessionDep,
    _: AdminOrStaff,
    category: Literal[
        "violation",
        "speeding",
        "driver_certification",
        "missing_log",
        "vehicle_recall",
        "inspection",
    ]
    | None = None,
    status_filter: Literal["open", "resolved", "all"] = "open",
) -> list[SafetyAlert]:
    statement = select(SafetyAlert)
    if category:
        statement = statement.where(SafetyAlert.category == category)
    if status_filter != "all":
        statement = statement.where(SafetyAlert.status == status_filter)
    return list(
        session.exec(statement.order_by(SafetyAlert.created_at.desc())).all()
    )


@router.post(
    "/alerts",
    response_model=ComplianceAlertOut,
    status_code=status.HTTP_201_CREATED,
)
def create_alert(
    payload: ComplianceAlertCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> SafetyAlert:
    values = payload.model_dump()
    values["title"] = values["title"].strip()
    values["entity_label"] = values["entity_label"].strip()
    values["description"] = values["description"].strip()
    if not values["title"] or not values["entity_label"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Alert title and vehicle or driver are required",
        )
    alert = SafetyAlert(**values)
    session.add(alert)
    session.flush()
    _add_score_snapshot(session, _current_safety_score(session))
    session.commit()
    session.refresh(alert)
    return alert


@router.get("/alerts/{alert_id}", response_model=ComplianceAlertOut)
def get_alert(alert_id: int, session: SessionDep, _: AdminOrStaff) -> SafetyAlert:
    return _alert_or_404(session, alert_id)


@router.patch("/alerts/{alert_id}/resolve", response_model=ComplianceAlertOut)
def resolve_alert(
    alert_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> SafetyAlert:
    alert = _alert_or_404(session, alert_id)
    if alert.status != "resolved":
        alert.status = "resolved"
        alert.resolved_at = datetime.now(timezone.utc)
        session.add(alert)
        session.flush()
        _add_score_snapshot(session, _current_safety_score(session))
        session.commit()
        session.refresh(alert)
    return alert


@router.get("/renewals", response_model=list[ComplianceRenewalOut])
def list_renewals(session: SessionDep, _: AdminOrStaff) -> list[ComplianceRenewalOut]:
    renewals = session.exec(
        select(ComplianceRenewal).order_by(ComplianceRenewal.due_date)
    ).all()
    return [_renewal_out(renewal) for renewal in renewals]


@router.post(
    "/renewals",
    response_model=ComplianceRenewalOut,
    status_code=status.HTTP_201_CREATED,
)
def create_renewal(
    payload: ComplianceRenewalCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> ComplianceRenewalOut:
    values = payload.model_dump()
    values["title"] = values["title"].strip()
    values["entity_label"] = values["entity_label"].strip()
    values["notes"] = values["notes"].strip()
    if not values["title"] or not values["entity_label"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Renewal description and vehicle or driver are required",
        )
    renewal = ComplianceRenewal(**values)
    session.add(renewal)
    session.flush()
    _add_score_snapshot(session, _current_safety_score(session))
    session.commit()
    session.refresh(renewal)
    return _renewal_out(renewal)


@router.get("/renewals/{renewal_id}", response_model=ComplianceRenewalOut)
def get_renewal(
    renewal_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> ComplianceRenewalOut:
    return _renewal_out(_renewal_or_404(session, renewal_id))


@router.patch(
    "/renewals/{renewal_id}/schedule",
    response_model=ComplianceRenewalOut,
)
def schedule_renewal(
    renewal_id: int,
    payload: ComplianceRenewalSchedule,
    session: SessionDep,
    _: AdminOrStaff,
) -> ComplianceRenewalOut:
    renewal = _renewal_or_404(session, renewal_id)
    if renewal.completed_at is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A completed renewal cannot be rescheduled",
        )
    if payload.scheduled_for < date.today():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="The scheduled date cannot be in the past",
        )
    renewal.scheduled_for = payload.scheduled_for
    session.add(renewal)
    session.commit()
    session.refresh(renewal)
    return _renewal_out(renewal)


@router.get("/trainings", response_model=list[TrainingCourseOut])
def list_training_courses(
    session: SessionDep,
    _: AdminOrStaff,
) -> list[TrainingCourseOut]:
    return _course_counts(session)


def _training_out(assignment: TrainingAssignment) -> TrainingAssignmentOut:
    return TrainingAssignmentOut.model_validate(
        {
            **assignment.model_dump(),
            "course_title": COURSES[assignment.course_key],
        }
    )


@router.get("/trainings/records", response_model=list[TrainingAssignmentOut])
def list_training_records(
    session: SessionDep,
    _: AdminOrStaff,
) -> list[TrainingAssignmentOut]:
    assignments = session.exec(
        select(TrainingAssignment).order_by(TrainingAssignment.created_at.desc())
    ).all()
    return [_training_out(assignment) for assignment in assignments]


@router.post(
    "/trainings/assign",
    response_model=TrainingAssignmentOut,
    status_code=status.HTTP_201_CREATED,
)
def assign_training(
    payload: TrainingAssignmentCreate,
    session: SessionDep,
    current_user: AdminOrStaff,
) -> TrainingAssignmentOut:
    if payload.course_key not in COURSES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Unknown training course",
        )
    driver_name = payload.driver_name.strip()
    if not driver_name:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Driver name is required",
        )
    assignment = TrainingAssignment(
        course_key=payload.course_key,
        driver_name=driver_name,
        due_date=payload.due_date,
        assigned_by=current_user.full_name,
    )
    session.add(assignment)
    session.commit()
    session.refresh(assignment)
    return _training_out(assignment)


@router.patch(
    "/trainings/records/{assignment_id}/complete",
    response_model=TrainingAssignmentOut,
)
def complete_training(
    assignment_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> TrainingAssignmentOut:
    assignment = session.get(TrainingAssignment, assignment_id)
    if assignment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Training assignment not found",
        )
    if assignment.status != "completed":
        assignment.status = "completed"
        assignment.completed_at = datetime.now(timezone.utc)
        session.add(assignment)
        session.commit()
        session.refresh(assignment)
    return _training_out(assignment)


@router.get("/audits", response_model=list[ComplianceAuditOut])
def list_audits(session: SessionDep, _: AdminOrStaff) -> list[ComplianceAudit]:
    return list(
        session.exec(
            select(ComplianceAudit).order_by(ComplianceAudit.audited_at.desc())
        ).all()
    )


@router.post(
    "/audits",
    response_model=ComplianceAuditOut,
    status_code=status.HTTP_201_CREATED,
)
def record_audit(
    payload: ComplianceAuditCreate,
    session: SessionDep,
    current_user: AdminOrStaff,
) -> ComplianceAudit:
    audit = ComplianceAudit(
        audited_by=current_user.full_name,
        notes=payload.notes,
    )
    session.add(audit)
    _add_score_snapshot(session, _current_safety_score(session))
    session.commit()
    session.refresh(audit)
    return audit
