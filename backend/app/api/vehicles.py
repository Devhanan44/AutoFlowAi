from datetime import date
from decimal import Decimal

from fastapi import APIRouter, HTTPException, Query, status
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
    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Vehicle update values cannot be null",
        )
    for field, value in updates.items():
        setattr(vehicle, field, value)
    session.add(vehicle)
    session.commit()
    session.refresh(vehicle)
    return vehicle
