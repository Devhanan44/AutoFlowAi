from datetime import date
from decimal import Decimal
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.api.deps import AdminOrStaff, SessionDep
from app.models.booking import Booking
from app.models.fleet import Vehicle
from app.models.staff import (
    MaintenanceLog,
    PayrollRecord,
    SparePart,
    SparePartDeduction,
    StaffMember,
    VehicleInspection,
)
from app.schemas.staff import (
    DutyUpdate,
    MaintenanceLogCreate,
    PartCreate,
    PartUpdate,
    PayrollCreate,
    PayrollOut,
    StaffCreate,
    StaffOut,
    StaffUpdate,
    VehicleInspectionCreate,
)
from app.services.payroll_pdf import generate_salary_slip_pdf

router = APIRouter(tags=["staff operations"])
staff_router = APIRouter(prefix="/staff")
workshop_router = APIRouter(prefix="/workshop")
payroll_router = APIRouter(prefix="/payroll")


@staff_router.get("/", response_model=list[StaffOut])
def list_staff(
    session: SessionDep,
    _: AdminOrStaff,
    search: str | None = None,
    role_type: str | None = None,
    duty_status: str | None = None,
    active: bool | None = True,
    limit: int = Query(default=500, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
) -> list[StaffMember]:
    statement = select(StaffMember)
    if active is not None:
        statement = statement.where(StaffMember.active == active)
    if role_type:
        statement = statement.where(StaffMember.role_type == role_type)
    if duty_status:
        statement = statement.where(StaffMember.status == duty_status)
    if search:
        term = f"%{search.strip()}%"
        statement = statement.where(
            (StaffMember.full_name.ilike(term))
            | (StaffMember.employee_no.ilike(term))
            | (StaffMember.email.ilike(term))
        )
    return list(
        session.exec(statement.order_by(StaffMember.full_name).offset(offset).limit(limit)).all()
    )


@staff_router.post("/", response_model=StaffOut, status_code=status.HTTP_201_CREATED)
def create_staff(
    payload: StaffCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> StaffMember:
    data = payload.model_dump()
    data["employee_no"] = data["employee_no"].strip().upper()
    if data["vehicle_id"] is not None and session.get(Vehicle, data["vehicle_id"]) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")
    member = StaffMember(**data)
    session.add(member)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An employee with this number already exists",
        ) from None
    session.refresh(member)
    return member


@staff_router.patch("/{staff_id}", response_model=StaffOut)
def update_staff(
    staff_id: int,
    payload: StaffUpdate,
    session: SessionDep,
    _: AdminOrStaff,
) -> StaffMember:
    member = session.get(StaffMember, staff_id)
    if member is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Staff member not found")
    updates = payload.model_dump(exclude_unset=True)
    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Staff update values cannot be null",
        )
    if updates.get("active") is False and member.trip_id is not None:
        active_trip = session.get(Booking, member.trip_id)
        if active_trip is not None and active_trip.status == "on_trip":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Complete the active trip before deactivating this driver",
            )
    if "employee_no" in updates:
        updates["employee_no"] = updates["employee_no"].strip().upper()
    for field, value in updates.items():
        setattr(member, field, value)
    session.add(member)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An employee with this number already exists",
        ) from None
    session.refresh(member)
    return member


@staff_router.patch("/{staff_id}/duty", response_model=StaffOut)
def update_duty(
    staff_id: int,
    payload: DutyUpdate,
    session: SessionDep,
    _: AdminOrStaff,
) -> StaffMember:
    member = session.get(StaffMember, staff_id)
    if member is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Staff member not found")
    updates = payload.model_dump(exclude_unset=True)
    if member.trip_id is not None:
        active_trip = session.get(Booking, member.trip_id)
        changing_trip = "trip_id" in updates and updates["trip_id"] != member.trip_id
        if active_trip is not None and active_trip.status == "on_trip" and (
            payload.status != "on-trip" or changing_trip
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Complete the active trip with a return inspection before changing duty or assignment",
            )
    if payload.status == "on-trip" and payload.trip_id is None and member.trip_id is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Assign a trip before setting a driver to on-trip",
        )
    if payload.status == "on-trip" and member.role_type != "driver":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Only drivers can be assigned to an active trip",
        )
    if "vehicle_id" in updates and updates["vehicle_id"] is not None:
        vehicle = session.get(Vehicle, updates["vehicle_id"])
        if vehicle is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")
    if "trip_id" in updates:
        old_trip = session.get(Booking, member.trip_id) if member.trip_id else None
        if old_trip is not None and old_trip.driver_id == member.id:
            old_trip.driver_id = None
            session.add(old_trip)
        if updates["trip_id"] is not None:
            if member.role_type != "driver":
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Only drivers can be assigned to a trip",
                )
            trip = session.get(Booking, updates["trip_id"])
            if trip is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
            if trip.status not in {"approved", "on_trip"}:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Only approved or active trips can be assigned",
                )
            if trip.driver_id not in {None, member.id}:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Trip already has a driver")
            requested_vehicle_id = updates.get("vehicle_id", member.vehicle_id)
            if requested_vehicle_id not in {None, trip.vehicle_id}:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Assigned vehicle must match the selected trip",
                )
            trip.driver_id = member.id
            session.add(trip)
        member.trip_id = updates.pop("trip_id")
        if member.trip_id is not None:
            trip = session.get(Booking, member.trip_id)
            if trip is not None:
                member.vehicle_id = trip.vehicle_id
    if "vehicle_id" in updates:
        requested_vehicle_id = updates.pop("vehicle_id")
        if requested_vehicle_id is not None or member.trip_id is None:
            member.vehicle_id = requested_vehicle_id
    member.status = payload.status
    if member.status == "on-trip" and member.trip_id is not None:
        trip = session.get(Booking, member.trip_id)
        if trip is not None and trip.status in {"approved", "on_trip"} and trip.start_odometer_km is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Record the pickup inspection before placing this driver on-trip",
            )
        if trip is not None and trip.status == "approved":
            trip.status = "on_trip"
            vehicle = session.get(Vehicle, trip.vehicle_id)
            if vehicle is not None:
                vehicle.status = "on_trip"
                session.add(vehicle)
            session.add(trip)
    session.add(member)
    session.commit()
    session.refresh(member)
    return member


@staff_router.get("/inspections")
def list_inspections(
    session: SessionDep,
    _: AdminOrStaff,
    vehicle_id: int | None = None,
    limit: int = Query(default=100, ge=1, le=500),
) -> list[VehicleInspection]:
    statement = select(VehicleInspection)
    if vehicle_id is not None:
        statement = statement.where(VehicleInspection.vehicle_id == vehicle_id)
    return list(
        session.exec(
            statement.order_by(VehicleInspection.created_at.desc()).limit(limit)
        ).all()
    )


@staff_router.post(
    "/inspections",
    status_code=status.HTTP_201_CREATED,
)
def create_inspection(
    payload: VehicleInspectionCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> VehicleInspection:
    member = session.get(StaffMember, payload.staff_id)
    vehicle = session.get(Vehicle, payload.vehicle_id)
    if member is None or not member.active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Active staff member not found")
    if vehicle is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")
    if payload.inspection_type == "pickup" and vehicle.status == "maintenance":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A vehicle in maintenance cannot be picked up",
        )
    if payload.inspection_type == "pickup" and member.role_type != "driver":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Only drivers can complete a pickup inspection",
        )
    if member.role_type == "driver" and member.vehicle_id not in {None, payload.vehicle_id}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The driver must inspect their currently assigned vehicle",
        )
    if payload.odometer_km < vehicle.current_mileage:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Inspection odometer cannot be less than the recorded vehicle mileage",
        )
    inspection = VehicleInspection(**payload.model_dump())
    vehicle.current_mileage = payload.odometer_km
    if payload.inspection_type == "pickup":
        vehicle.status = "on_trip"
        if member.role_type == "driver":
            member.status = "on-trip"
            member.vehicle_id = vehicle.id
        if member.trip_id is not None:
            if member.role_type != "driver":
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Only a driver can complete a trip pickup inspection",
                )
            trip = session.get(Booking, member.trip_id)
            if trip is not None and trip.status in {"approved", "on_trip"}:
                if trip.vehicle_id != vehicle.id:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Inspection vehicle does not match the assigned trip",
                    )
                if trip.driver_id not in {None, member.id}:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Trip already has a driver")
                trip.driver_id = member.id
                trip.status = "on_trip"
                trip.start_odometer_km = payload.odometer_km
                session.add(trip)
    else:
        if member.trip_id is not None and member.role_type == "driver":
            trip = session.get(Booking, member.trip_id)
            if trip is not None and trip.status == "on_trip":
                if trip.corporate_contract_id is not None and trip.start_odometer_km is None:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail="A pickup inspection is required before returning this corporate trip",
                    )
                if trip.start_odometer_km is not None and payload.odometer_km < trip.start_odometer_km:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail="Return odometer cannot be less than the pickup reading",
                    )
                trip.status = "completed"
                trip.end_odometer_km = payload.odometer_km
                session.add(trip)
            elif trip is not None and trip.status == "approved" and trip.driver_id == member.id:
                trip.driver_id = None
                session.add(trip)
            member.trip_id = None
        if member.role_type == "driver":
            member.status = "on-duty"
        if vehicle.status != "maintenance":
            vehicle.status = "available"
    session.add(inspection)
    session.add(vehicle)
    session.add(member)
    session.commit()
    session.refresh(inspection)
    return inspection


@workshop_router.get("/parts")
def list_parts(session: SessionDep, _: AdminOrStaff) -> list[SparePart]:
    return list(session.exec(select(SparePart).order_by(SparePart.name)).all())


@workshop_router.post("/parts", status_code=status.HTTP_201_CREATED)
def create_part(
    payload: PartCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> SparePart:
    part = SparePart(**{**payload.model_dump(), "sku": payload.sku.strip().upper()})
    session.add(part)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists") from None
    session.refresh(part)
    return part


@workshop_router.patch("/parts/{part_id}")
def update_part(
    part_id: int,
    payload: PartUpdate,
    session: SessionDep,
    _: AdminOrStaff,
) -> SparePart:
    part = session.get(SparePart, part_id)
    if part is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Spare part not found")
    for field, value in payload.model_dump().items():
        setattr(part, field, value)
    part.name = part.name.strip()
    part.sku = part.sku.strip().upper()
    session.add(part)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists") from None
    session.refresh(part)
    return part


@workshop_router.patch("/parts/{part_id}/restock")
def restock_part(
    part_id: int,
    session: SessionDep,
    _: AdminOrStaff,
    quantity: int = Query(gt=0),
) -> SparePart:
    part = session.get(SparePart, part_id)
    if part is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Spare part not found")
    part.quantity += quantity
    session.add(part)
    session.commit()
    session.refresh(part)
    return part


@workshop_router.patch("/parts/{part_id}/issue")
def issue_part(
    part_id: int,
    session: SessionDep,
    _: AdminOrStaff,
    quantity: int = Query(gt=0),
    reason: str = Query(default="Manual stock issue", min_length=1, max_length=300),
) -> SparePart:
    part = session.get(SparePart, part_id)
    if part is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Spare part not found")
    reason = reason.strip()
    if not reason:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="An issue reason is required",
        )
    if part.quantity < quantity:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Insufficient stock for {part.name}",
        )
    part.quantity -= quantity
    session.add(part)
    session.add(
        SparePartDeduction(
            part_id=part.id,
            quantity=quantity,
            unit_cost_pkr=part.unit_cost_pkr,
            reason=reason,
        )
    )
    session.commit()
    session.refresh(part)
    return part


@workshop_router.get("/deductions")
def list_part_deductions(
    session: SessionDep,
    _: AdminOrStaff,
    limit: int = Query(default=50, ge=1, le=200),
) -> list[SparePartDeduction]:
    statement = select(SparePartDeduction).order_by(SparePartDeduction.created_at.desc()).limit(limit)
    return list(session.exec(statement).all())


@workshop_router.get("/maintenance-logs")
def list_maintenance_logs(
    session: SessionDep,
    _: AdminOrStaff,
    vehicle_id: int | None = None,
) -> list[MaintenanceLog]:
    statement = select(MaintenanceLog)
    if vehicle_id is not None:
        statement = statement.where(MaintenanceLog.vehicle_id == vehicle_id)
    return list(session.exec(statement.order_by(MaintenanceLog.created_at.desc())).all())


@workshop_router.post("/maintenance-logs", status_code=status.HTTP_201_CREATED)
def create_maintenance_log(
    payload: MaintenanceLogCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> MaintenanceLog:
    member = session.get(StaffMember, payload.staff_id)
    vehicle = session.get(Vehicle, payload.vehicle_id)
    if member is None or not member.active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Active staff member not found")
    if vehicle is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")
    if vehicle.status == "on_trip":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An active trip vehicle cannot be sent to the workshop",
        )
    if payload.mileage_km is not None and payload.mileage_km < vehicle.current_mileage:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Service odometer cannot be less than the recorded vehicle mileage",
        )
    quantities: dict[int, int] = {}
    for usage in payload.parts_used:
        quantities[usage.part_id] = quantities.get(usage.part_id, 0) + usage.quantity
    parts: dict[int, SparePart] = {}
    for part_id, quantity in quantities.items():
        part = session.get(SparePart, part_id)
        if part is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Spare part {part_id} not found")
        if part.quantity < quantity:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Insufficient stock for {part.name}",
            )
        parts[part_id] = part
    for part_id, quantity in quantities.items():
        parts[part_id].quantity -= quantity
        session.add(parts[part_id])
    log = MaintenanceLog(
        **{
            **payload.model_dump(exclude={"parts_used"}),
            "parts_used": [usage.model_dump() for usage in payload.parts_used],
        }
    )
    vehicle.status = "maintenance" if payload.maintenance_status == "in_workshop" else "available"
    if payload.mileage_km is not None:
        vehicle.current_mileage = payload.mileage_km
    member.status = "in-workshop" if payload.maintenance_status == "in_workshop" else "on-duty"
    session.add(log)
    session.flush()
    for part_id, quantity in quantities.items():
        session.add(
            SparePartDeduction(
                part_id=part_id,
                vehicle_id=vehicle.id,
                quantity=quantity,
                unit_cost_pkr=parts[part_id].unit_cost_pkr,
                reason=f"Job card #{log.id}",
            )
        )
    session.add(vehicle)
    session.add(member)
    session.commit()
    session.refresh(log)
    return log


def _payroll_out(record: PayrollRecord, staff: StaffMember) -> dict[str, object]:
    return {
        "id": record.id,
        "employee_id": staff.id,
        "employee_name": staff.full_name,
        "month": record.month,
        "base_pay_pkr": record.base_pay_pkr,
        "trip_bonus_pkr": record.trip_bonus_pkr,
        "completed_trips": record.completed_trips,
        "gross_pay_pkr": record.base_pay_pkr + record.trip_bonus_pkr,
        "status": "generated",
        "pdf_url": record.pdf_url,
        "created_at": record.created_at,
    }


@payroll_router.get("/", response_model=list[PayrollOut])
def list_payroll(session: SessionDep, _: AdminOrStaff) -> list[dict[str, object]]:
    rows = session.exec(
        select(PayrollRecord, StaffMember)
        .join(StaffMember, PayrollRecord.staff_id == StaffMember.id)
        .order_by(PayrollRecord.month.desc(), StaffMember.full_name)
    ).all()
    return [_payroll_out(record, staff) for record, staff in rows]


@payroll_router.post("/salary-slips", response_model=PayrollOut)
def create_salary_slip(
    payload: PayrollCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> dict[str, object]:
    staff = session.get(StaffMember, payload.employee_id)
    if staff is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Staff member not found")
    year, month_number = (int(value) for value in payload.month.split("-"))
    month_start = date(year, month_number, 1)
    next_month = date(year + (month_number == 12), 1 if month_number == 12 else month_number + 1, 1)
    trip_count = session.exec(
        select(func.count()).select_from(Booking).where(
            Booking.driver_id == staff.id,
            Booking.status == "completed",
            Booking.pickup_date >= month_start,
            Booking.pickup_date < next_month,
        )
    ).one()
    base_pay = Decimal(staff.base_salary_pkr)
    trip_bonus = (Decimal(staff.trip_bonus_pkr) * int(trip_count)).quantize(Decimal("0.01"))
    pdf_path = generate_salary_slip_pdf(staff, payload.month, base_pay, trip_bonus, int(trip_count))
    record = session.exec(
        select(PayrollRecord).where(
            PayrollRecord.staff_id == staff.id,
            PayrollRecord.month == payload.month,
        )
    ).first()
    if record is None:
        record = PayrollRecord(
            staff_id=staff.id,
            month=payload.month,
            base_pay_pkr=base_pay,
            trip_bonus_pkr=trip_bonus,
            completed_trips=int(trip_count),
            pdf_url="/payroll/pending/salary-slip",
        )
    else:
        record.base_pay_pkr = base_pay
        record.trip_bonus_pkr = trip_bonus
        record.completed_trips = int(trip_count)
        record.pdf_url = f"/payroll/{record.id}/salary-slip"
    session.add(record)
    try:
        session.flush()
        record.pdf_url = f"/payroll/{record.id}/salary-slip"
        session.add(record)
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Payroll record could not be saved") from None
    session.refresh(record)
    return _payroll_out(record, staff)


@payroll_router.get("/{record_id}/salary-slip")
def download_salary_slip(
    record_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> FileResponse:
    record = session.get(PayrollRecord, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payroll record not found")
    staff = session.get(StaffMember, record.staff_id)
    if staff is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Staff member not found")
    path = Path(__file__).resolve().parents[2] / "private" / "salary-slips" / f"salary-slip-{staff.id}-{record.month}.pdf"
    if not path.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Salary slip PDF not found")
    return FileResponse(
        path,
        media_type="application/pdf",
        filename=path.name,
        headers={"Cache-Control": "private, no-store"},
    )


router.include_router(staff_router)
router.include_router(workshop_router)
router.include_router(payroll_router)
