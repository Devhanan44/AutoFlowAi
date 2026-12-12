from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import or_
from sqlmodel import Session, select

from app.api.deps import AdminOrStaff, SessionDep
from app.models.fleet import Vehicle
from app.models.maintenance import MaintenanceWorkOrder
from app.models.staff import StaffMember
from app.schemas.maintenance import (
    MaintenanceCategory,
    MaintenancePriority,
    MaintenanceStatus,
    MaintenanceWorkOrderCreate,
    MaintenanceWorkOrderOut,
    MaintenanceWorkOrderUpdate,
)

router = APIRouter(prefix="/maintenance/work-orders", tags=["vehicle maintenance"])
MECHANIC_ROLES = {"mechanic", "workshop"}


def _validate_mechanic(session: Session, mechanic_id: int) -> StaffMember:
    mechanic = session.get(StaffMember, mechanic_id)
    if mechanic is None or not mechanic.active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Active mechanic not found")
    if mechanic.role_type not in MECHANIC_ROLES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Work orders can only be assigned to mechanics or workshop staff",
        )
    return mechanic


def _to_work_order_out(
    order: MaintenanceWorkOrder,
    vehicle: Vehicle,
    mechanic: StaffMember | None,
) -> MaintenanceWorkOrderOut:
    if order.id is None or order.work_order_code is None:
        raise RuntimeError("Work order must be persisted before it can be returned")
    return MaintenanceWorkOrderOut(
        id=order.id,
        work_order_code=order.work_order_code,
        vehicle_id=order.vehicle_id,
        vehicle_name=f"{vehicle.brand} {vehicle.name}".strip(),
        vehicle_plate=vehicle.plate_number,
        vehicle_category=vehicle.category,
        category=order.category,
        service_type=order.service_type,
        priority=order.priority,
        assigned_mechanic_id=order.assigned_mechanic_id,
        assigned_mechanic_name=mechanic.full_name if mechanic else None,
        status=order.status,
        description=order.description,
        odometer_km=order.odometer_km,
        scheduled_at=order.scheduled_at,
        estimated_cost_pkr=order.estimated_cost_pkr,
        actual_cost_pkr=order.actual_cost_pkr,
        created_at=order.created_at,
        updated_at=order.updated_at,
        completed_at=order.completed_at,
    )


@router.get("/", response_model=list[MaintenanceWorkOrderOut])
def list_work_orders(
    session: SessionDep,
    _: AdminOrStaff,
    search: str | None = Query(default=None, max_length=160),
    category: MaintenanceCategory | None = None,
    status_filter: MaintenanceStatus | None = Query(default=None, alias="status"),
    priority: MaintenancePriority | None = None,
    limit: int = Query(default=500, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
) -> list[MaintenanceWorkOrderOut]:
    statement = (
        select(MaintenanceWorkOrder, Vehicle, StaffMember)
        .join(Vehicle, MaintenanceWorkOrder.vehicle_id == Vehicle.id)
        .outerjoin(
            StaffMember,
            MaintenanceWorkOrder.assigned_mechanic_id == StaffMember.id,
        )
    )
    if category:
        statement = statement.where(MaintenanceWorkOrder.category == category)
    if status_filter:
        statement = statement.where(MaintenanceWorkOrder.status == status_filter)
    if priority:
        statement = statement.where(MaintenanceWorkOrder.priority == priority)
    if search and search.strip():
        term = f"%{search.strip()}%"
        statement = statement.where(
            or_(
                MaintenanceWorkOrder.work_order_code.ilike(term),
                MaintenanceWorkOrder.service_type.ilike(term),
                MaintenanceWorkOrder.description.ilike(term),
                Vehicle.brand.ilike(term),
                Vehicle.name.ilike(term),
                Vehicle.plate_number.ilike(term),
                StaffMember.full_name.ilike(term),
            )
        )

    statement = (
        statement.order_by(
            MaintenanceWorkOrder.scheduled_at,
            MaintenanceWorkOrder.created_at.desc(),
        )
        .offset(offset)
        .limit(limit)
    )
    return [
        _to_work_order_out(order, vehicle, mechanic)
        for order, vehicle, mechanic in session.exec(statement).all()
    ]


@router.post(
    "/",
    response_model=MaintenanceWorkOrderOut,
    status_code=status.HTTP_201_CREATED,
)
def create_work_order(
    payload: MaintenanceWorkOrderCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> MaintenanceWorkOrderOut:
    vehicle = session.get(Vehicle, payload.vehicle_id)
    if vehicle is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")
    if payload.odometer_km is not None and payload.odometer_km < vehicle.current_mileage:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Work order odometer cannot be below the vehicle's recorded mileage",
        )

    mechanic = (
        _validate_mechanic(session, payload.assigned_mechanic_id)
        if payload.assigned_mechanic_id is not None
        else None
    )
    order = MaintenanceWorkOrder(
        **payload.model_dump(exclude={"odometer_km"}),
        odometer_km=payload.odometer_km
        if payload.odometer_km is not None
        else vehicle.current_mileage,
    )
    session.add(order)
    session.flush()
    if order.id is None:
        raise RuntimeError("Work order ID was not generated")
    order.work_order_code = f"WO-{order.id:04d}"
    if order.status == "completed":
        order.completed_at = datetime.now(timezone.utc)
    session.add(order)
    session.commit()
    session.refresh(order)
    return _to_work_order_out(order, vehicle, mechanic)


@router.patch("/{work_order_id}", response_model=MaintenanceWorkOrderOut)
def update_work_order(
    work_order_id: int,
    payload: MaintenanceWorkOrderUpdate,
    session: SessionDep,
    _: AdminOrStaff,
) -> MaintenanceWorkOrderOut:
    order = session.get(MaintenanceWorkOrder, work_order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Work order not found")

    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least one work order field must be provided",
        )
    for field in ("status", "priority"):
        if field in updates and updates[field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be null",
            )
    if "assigned_mechanic_id" in updates and updates["assigned_mechanic_id"] is not None:
        _validate_mechanic(session, updates["assigned_mechanic_id"])

    next_status = updates.get("status", order.status)
    next_schedule = updates.get("scheduled_at", order.scheduled_at)
    if next_status == "scheduled" and next_schedule is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A scheduled date and time are required for scheduled work orders",
        )
    if updates.get("actual_cost_pkr") is not None and next_status != "completed":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Actual cost can only be recorded for completed work orders",
        )

    for field, value in updates.items():
        setattr(order, field, value)
    if "status" in updates:
        if next_status == "completed":
            order.completed_at = datetime.now(timezone.utc)
        else:
            order.completed_at = None
    order.updated_at = datetime.now(timezone.utc)
    session.add(order)
    session.commit()
    session.refresh(order)

    vehicle = session.get(Vehicle, order.vehicle_id)
    if vehicle is None:
        raise RuntimeError("A persisted work order references a missing vehicle")
    mechanic = (
        session.get(StaffMember, order.assigned_mechanic_id)
        if order.assigned_mechanic_id is not None
        else None
    )
    return _to_work_order_out(order, vehicle, mechanic)


@router.delete("/{work_order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_work_order(
    work_order_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> Response:
    order = session.get(MaintenanceWorkOrder, work_order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Work order not found")
    session.delete(order)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
