import secrets
from decimal import Decimal

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.api.deps import AdminOrStaff, CurrentUser, SessionDep
from app.models.booking import Booking
from app.models.corporate import CorporateContract
from app.models.fleet import Vehicle
from app.models.kyc import KYCDocument
from app.models.user import User
from app.schemas.booking import (
    BookingCreate,
    BookingDashboardRead,
    BookingStatusUpdate,
    TollChallanUpdate,
)

router = APIRouter(prefix="/bookings", tags=["bookings"])
ACTIVE_BOOKING_STATUSES = ("pending", "approved", "on_trip")
DRIVER_DAILY_FEE = Decimal("2500.00")
SURGE_MULTIPLIER = Decimal("1.15")


def _new_booking_code(session: SessionDep) -> str:
    for _ in range(10):
        code = f"AF-{secrets.token_hex(3).upper()}"
        existing = session.exec(
            select(Booking.id).where(Booking.booking_code == code)
        ).first()
        if existing is None:
            return code
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Could not generate a unique booking code",
    )


@router.post(
    "/",
    response_model=Booking,
    status_code=status.HTTP_201_CREATED,
)
def create_booking(
    payload: BookingCreate,
    session: SessionDep,
    current_user: CurrentUser,
) -> Booking:
    if current_user.is_blacklisted:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Blacklisted users cannot create bookings",
        )
    if payload.corporate_contract_id is not None:
        contract = session.get(CorporateContract, payload.corporate_contract_id)
        if (
            current_user.role != "corporate_client"
            or contract is None
            or not contract.is_active
            or contract.contact_user_id != current_user.id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="An active corporate contract belonging to this user is required",
            )

    vehicle = session.exec(
        select(Vehicle)
        .where(Vehicle.id == payload.vehicle_id)
        .with_for_update()
    ).first()
    if vehicle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found",
        )
    if vehicle.status == "maintenance":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Vehicle is under maintenance",
        )

    overlapping_booking = session.exec(
        select(Booking.id).where(
            Booking.vehicle_id == payload.vehicle_id,
            Booking.status.in_(ACTIVE_BOOKING_STATUSES),
            Booking.pickup_date < payload.return_date,
            Booking.return_date > payload.pickup_date,
        )
    ).first()
    if overlapping_booking is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Vehicle already has a booking for these dates",
        )

    total_vehicles = session.exec(
        select(func.count()).select_from(Vehicle)
    ).one()
    on_trip_vehicles = session.exec(
        select(func.count()).select_from(Vehicle).where(Vehicle.status == "on_trip")
    ).one()
    surge = (
        SURGE_MULTIPLIER
        if total_vehicles > 0 and on_trip_vehicles * 100 >= total_vehicles * 85
        else Decimal("1.00")
    )
    base_rate = Decimal(vehicle.base_rate_per_day)
    daily_rate = (
        base_rate * Decimal(vehicle.dynamic_rate_multiplier) * surge
        + (DRIVER_DAILY_FEE if payload.with_driver else Decimal("0.00"))
    ).quantize(Decimal("0.01"))
    days = (payload.return_date - payload.pickup_date).days
    user_id = current_user.id
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User account is missing its identifier",
        )

    booking = Booking(
        booking_code=_new_booking_code(session),
        user_id=user_id,
        vehicle_id=vehicle.id,
        pickup_date=payload.pickup_date,
        return_date=payload.return_date,
        destination=payload.destination.strip(),
        with_driver=payload.with_driver,
        corporate_contract_id=payload.corporate_contract_id,
        status="pending",
        daily_rate=daily_rate,
        total_price=daily_rate * days,
        security_deposit=(base_rate * 2).quantize(Decimal("0.01")),
    )
    session.add(booking)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not save the booking because of a unique identifier conflict",
        ) from None
    session.refresh(booking)
    return booking


@router.get("/my-bookings", response_model=list[Booking])
def list_my_bookings(
    session: SessionDep,
    current_user: CurrentUser,
) -> list[Booking]:
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User account is missing its identifier",
        )
    statement = select(Booking).where(Booking.user_id == current_user.id)
    return list(session.exec(statement).all())


@router.get("/", response_model=list[BookingDashboardRead])
def list_all_bookings(
    session: SessionDep,
    _: AdminOrStaff,
) -> list[BookingDashboardRead]:
    records = session.exec(
        select(Booking, User, Vehicle, KYCDocument, CorporateContract)
        .join(User, User.id == Booking.user_id)
        .join(Vehicle, Vehicle.id == Booking.vehicle_id)
        .outerjoin(KYCDocument, KYCDocument.user_id == Booking.user_id)
        .outerjoin(CorporateContract, CorporateContract.id == Booking.corporate_contract_id)
        .order_by(Booking.id.desc())
    ).all()

    dashboard_bookings = []
    for booking, customer, vehicle, kyc_document, contract in records:
        if contract is not None:
            customer_name = contract.company_name
            customer_type = "Corporate"
        else:
            customer_name = customer.full_name
            customer_type = "Corporate" if customer.role == "corporate_client" else "Individual"

        if kyc_document is None:
            kyc_status = "not_submitted"
        elif kyc_document.is_verified:
            kyc_status = "approved"
        elif kyc_document.is_valid:
            kyc_status = "pending"
        else:
            kyc_status = "rejected"

        dashboard_bookings.append(
            BookingDashboardRead.model_validate(
                {
                    **booking.model_dump(),
                    "customer_name": customer_name,
                    "customer_type": customer_type,
                    "vehicle_name": vehicle.name,
                    "kyc_status": kyc_status,
                }
            )
        )
    return dashboard_bookings


@router.post("/{booking_id}/toll-challan", response_model=Booking)
def attach_toll_challan(
    booking_id: int,
    payload: TollChallanUpdate,
    session: SessionDep,
    _: AdminOrStaff,
) -> Booking:
    booking = session.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )
    booking.mtag_amount = payload.mtag_amount_pkr
    booking.challan_amount = payload.challan_amount_pkr
    booking.charge_reference = payload.reference
    session.add(booking)
    session.commit()
    session.refresh(booking)
    return booking


@router.patch("/{booking_id}/status", response_model=Booking)
def update_booking_status(
    booking_id: int,
    payload: BookingStatusUpdate,
    session: SessionDep,
    _: AdminOrStaff,
) -> Booking:
    booking = session.exec(
        select(Booking).where(Booking.id == booking_id).with_for_update()
    ).first()
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )
    vehicle = session.exec(
        select(Vehicle)
        .where(Vehicle.id == booking.vehicle_id)
        .with_for_update()
    ).first()
    if vehicle is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The booking's vehicle no longer exists",
        )

    booking.status = payload.status
    if "driver_id" in payload.model_fields_set:
        booking.driver_id = payload.driver_id
    if payload.start_odometer_km is not None:
        booking.start_odometer_km = payload.start_odometer_km
    if payload.end_odometer_km is not None:
        booking.end_odometer_km = payload.end_odometer_km
    if (
        booking.start_odometer_km is not None
        and booking.end_odometer_km is not None
        and booking.end_odometer_km < booking.start_odometer_km
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End odometer reading cannot be less than the start reading",
        )
    if (
        booking.corporate_contract_id is not None
        and payload.status == "on_trip"
        and booking.start_odometer_km is None
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A start odometer reading is required for corporate trips",
        )
    if (
        booking.corporate_contract_id is not None
        and payload.status == "completed"
        and (booking.start_odometer_km is None or booking.end_odometer_km is None)
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Start and end odometer readings are required to complete a corporate trip",
        )
    if payload.status == "on_trip" and booking.start_odometer_km is not None:
        if booking.start_odometer_km < vehicle.current_mileage:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Start odometer cannot be less than the vehicle's current mileage",
            )
        vehicle.current_mileage = booking.start_odometer_km
    if payload.status == "completed" and booking.end_odometer_km is not None:
        vehicle.current_mileage = booking.end_odometer_km
    if payload.status == "on_trip":
        vehicle.status = "on_trip"
    elif payload.status in {"completed", "cancelled"}:
        vehicle.status = "available"

    session.add(booking)
    session.add(vehicle)
    session.commit()
    session.refresh(booking)
    return booking
