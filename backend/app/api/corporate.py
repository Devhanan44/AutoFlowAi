from datetime import date, timedelta
from decimal import Decimal

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import desc
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.api.deps import AdminOnly, CurrentUser, SessionDep
from app.models.booking import Booking
from app.models.corporate import CorporateContract
from app.models.fleet import Vehicle
from app.models.user import User
from app.schemas.corporate import (
    CorporateContractCreate,
    CorporateContractOut,
    CorporateContractSummary,
)

router = APIRouter(prefix="/corporate", tags=["corporate"])
BILLABLE_BOOKING_STATUSES = {"approved", "on_trip", "completed"}
MILEAGE_STATUSES = {"on_trip", "completed"}


@router.post(
    "/contracts",
    response_model=CorporateContractOut,
    status_code=status.HTTP_201_CREATED,
)
def create_contract(
    payload: CorporateContractCreate,
    session: SessionDep,
    _: AdminOnly,
) -> CorporateContract:
    contact_user = session.exec(
        select(User)
        .where(User.id == payload.contact_user_id)
        .with_for_update()
    ).first()
    if contact_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Corporate contact user not found",
        )
    if contact_user.role != "corporate_client":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Contact user must have the corporate_client role",
        )
    active_contract = session.exec(
        select(CorporateContract).where(
            CorporateContract.contact_user_id == payload.contact_user_id,
            CorporateContract.is_active.is_(True),
        )
    ).first()
    if active_contract is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This user already has an active corporate contract",
        )

    contract = CorporateContract(**payload.model_dump())
    session.add(contract)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A corporate contract with this NTN already exists",
        ) from None
    session.refresh(contract)
    return contract


@router.get("/my-contract", response_model=CorporateContractSummary)
def get_my_contract(
    session: SessionDep,
    current_user: CurrentUser,
) -> CorporateContractSummary:
    if current_user.role != "corporate_client":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Corporate client access required",
        )
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User account is missing its identifier",
        )

    contract = session.exec(
        select(CorporateContract)
        .where(
            CorporateContract.contact_user_id == current_user.id,
            CorporateContract.is_active.is_(True),
        )
        .order_by(desc(CorporateContract.id))
    ).first()
    if contract is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active corporate contract was found",
        )
    if contract.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Corporate contract is missing its identifier",
        )

    bookings = list(
        session.exec(
            select(Booking)
            .where(Booking.corporate_contract_id == contract.id)
            .order_by(desc(Booking.pickup_date))
        ).all()
    )
    today = date.today()
    month_start = today.replace(day=1)
    next_month = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)
    current_month_bookings = [
        booking
        for booking in bookings
        if month_start <= booking.pickup_date < next_month
    ]

    monthly_rental_total = sum(
        (
            booking.total_price
            for booking in current_month_bookings
            if booking.status in BILLABLE_BOOKING_STATUSES
        ),
        start=Decimal("0.00"),
    )
    monthly_distance_km = 0
    unmeasured_trips = 0
    for booking in current_month_bookings:
        if booking.status not in MILEAGE_STATUSES:
            continue
        start_reading = booking.start_odometer_km
        end_reading = booking.end_odometer_km
        if end_reading is None and booking.status == "on_trip" and start_reading is not None:
            vehicle = session.get(Vehicle, booking.vehicle_id)
            if vehicle is not None:
                end_reading = vehicle.current_mileage
        if start_reading is None or end_reading is None:
            unmeasured_trips += 1
            continue
        if end_reading < start_reading:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Booking {booking.booking_code} has invalid odometer readings",
            )
        monthly_distance_km += end_reading - start_reading

    overage_km = max(0, monthly_distance_km - contract.monthly_km_limit)
    overage_charge = (
        Decimal(overage_km) * contract.extra_km_rate
    ).quantize(Decimal("0.01"))
    return CorporateContractSummary(
        contract=CorporateContractOut.model_validate(contract),
        bookings=bookings,
        month_start=month_start,
        month_end=next_month - timedelta(days=1),
        monthly_distance_km=monthly_distance_km,
        overage_km=overage_km,
        unmeasured_trips=unmeasured_trips,
        monthly_rental_total_pkr=monthly_rental_total,
        overage_charge_pkr=overage_charge,
        total_monthly_bill_pkr=monthly_rental_total + overage_charge,
    )
