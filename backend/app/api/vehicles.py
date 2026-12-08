from datetime import date
from decimal import Decimal

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.api.deps import AdminOrStaff, SessionDep
from app.models.booking import Booking
from app.models.fleet import Vehicle
from app.schemas.vehicle import VehicleCreate, VehicleUpdate

router = APIRouter(prefix="/vehicles", tags=["vehicles"])
ACTIVE_BOOKING_STATUSES = ("pending", "approved", "on_trip")


@router.post(
    "/",
    response_model=Vehicle,
    status_code=status.HTTP_201_CREATED,
)
def create_vehicle(
    payload: VehicleCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> Vehicle:
    plate_number = payload.plate_number.strip().upper()
    existing_vehicle = session.exec(
        select(Vehicle).where(Vehicle.plate_number == plate_number)
    ).first()
    if existing_vehicle is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A vehicle with this plate number already exists",
        )

    vehicle_data = payload.model_dump()
    vehicle_data["plate_number"] = plate_number
    vehicle_data["chassis_no"] = payload.chassis_no.strip().upper()
    vehicle = Vehicle(**vehicle_data)
    session.add(vehicle)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A vehicle with this plate number or chassis number already exists",
        ) from None
    session.refresh(vehicle)
    return vehicle


@router.get("/", response_model=list[Vehicle])
def list_vehicles(
    session: SessionDep,
    category: str | None = None,
    transmission: str | None = None,
    min_seats: int | None = Query(default=None, gt=0),
    max_budget: Decimal | None = Query(default=None, gt=0),
    pickup_date: date | None = None,
    return_date: date | None = None,
) -> list[Vehicle]:
    if (pickup_date is None) != (return_date is None):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="pickup_date and return_date must be provided together",
        )
    if pickup_date is not None and return_date is not None:
        if return_date <= pickup_date:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="return_date must be after pickup_date",
            )

    statement = select(Vehicle).where(Vehicle.status != "maintenance")
    if category:
        statement = statement.where(Vehicle.category == category)
    if transmission:
        statement = statement.where(Vehicle.transmission == transmission)
    if min_seats is not None:
        statement = statement.where(Vehicle.seats >= min_seats)
    if max_budget is not None:
        statement = statement.where(Vehicle.base_rate_per_day <= max_budget)
    if pickup_date is not None and return_date is not None:
        overlapping_bookings = select(Booking.vehicle_id).where(
            Booking.status.in_(ACTIVE_BOOKING_STATUSES),
            Booking.pickup_date < return_date,
            Booking.return_date > pickup_date,
        )
        statement = statement.where(~Vehicle.id.in_(overlapping_bookings))
    return list(session.exec(statement).all())


@router.get("/fleet", response_model=list[Vehicle])
def list_fleet_vehicles(
    session: SessionDep,
    _: AdminOrStaff,
) -> list[Vehicle]:
    return list(session.exec(select(Vehicle).order_by(Vehicle.id)).all())


@router.get("/{vehicle_id}", response_model=Vehicle)
def get_vehicle(
    vehicle_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> Vehicle:
    vehicle = session.get(Vehicle, vehicle_id)
    if vehicle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found",
        )
    return vehicle


@router.patch("/{vehicle_id}", response_model=Vehicle)
def update_vehicle(
    vehicle_id: int,
    payload: VehicleUpdate,
    session: SessionDep,
    _: AdminOrStaff,
) -> Vehicle:
    vehicle = session.get(Vehicle, vehicle_id)
    if vehicle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found",
        )

    updates = payload.model_dump(exclude_unset=True)
    required_fields = {
        "name",
        "brand",
        "model_year",
        "plate_number",
        "chassis_no",
        "category",
        "seats",
        "transmission",
        "base_rate_per_day",
        "dynamic_rate_multiplier",
        "status",
        "current_mileage",
    }
    if any(value is None and field in required_fields for field, value in updates.items()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Vehicle update values cannot be null",
        )
    if isinstance(updates.get("plate_number"), str):
        updates["plate_number"] = updates["plate_number"].strip().upper()
    if isinstance(updates.get("chassis_no"), str):
        updates["chassis_no"] = updates["chassis_no"].strip().upper()
    for field, value in updates.items():
        setattr(vehicle, field, value)
    session.add(vehicle)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A vehicle with this plate number or chassis number already exists",
        ) from None
    session.refresh(vehicle)
    return vehicle


@router.delete("/{vehicle_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicle(
    vehicle_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> Response:
    vehicle = session.get(Vehicle, vehicle_id)
    if vehicle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found",
        )
    booking = session.exec(
        select(Booking).where(Booking.vehicle_id == vehicle_id)
    ).first()
    if booking is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Vehicles with booking history cannot be deleted",
        )
    session.delete(vehicle)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
