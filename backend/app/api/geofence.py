from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query, status
from sqlmodel import select

from app.api.deps import AdminOrStaff, SessionDep
from app.models.booking import Booking
from app.models.fleet import Vehicle
from app.models.geofence import GeofenceAlert, GeofenceZone
from app.services.vehicle_telemetry import build_vehicle_telemetry
from app.schemas.geofence import (
    GeofenceAlertOut,
    GeofenceAlertCreate,
    GeofenceZoneCreate,
    GeofenceZoneOut,
    GeofenceZoneUpdate,
)

router = APIRouter(prefix="/geofence", tags=["geofencing"])


@router.get("/zones", response_model=list[GeofenceZoneOut])
def list_zones(session: SessionDep, _: AdminOrStaff) -> list[GeofenceZone]:
    return list(session.exec(select(GeofenceZone).order_by(GeofenceZone.id)).all())


@router.post(
    "/zones",
    response_model=GeofenceZoneOut,
    status_code=status.HTTP_201_CREATED,
)
def create_zone(
    payload: GeofenceZoneCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> GeofenceZone:
    zone = GeofenceZone(**payload.model_dump())
    session.add(zone)
    session.commit()
    session.refresh(zone)
    return zone


@router.patch("/zones/{zone_id}", response_model=GeofenceZoneOut)
def update_zone(
    zone_id: int,
    payload: GeofenceZoneUpdate,
    session: SessionDep,
    _: AdminOrStaff,
) -> GeofenceZone:
    zone = session.get(GeofenceZone, zone_id)
    if zone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Geofence not found")
    updates = payload.model_dump(exclude_unset=True)
    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Geofence update values cannot be null",
        )
    if "coordinates" in updates or "zone_type" in updates:
        zone_type = updates.get("zone_type", zone.zone_type)
        coordinates = updates.get("coordinates", zone.coordinates)
        minimum = 2 if "linear" in zone_type.lower() or "route" in zone_type.lower() else 3
        if len(coordinates) < minimum:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"This boundary type requires at least {minimum} points",
            )
    for field, value in updates.items():
        setattr(zone, field, value)
    session.add(zone)
    session.commit()
    session.refresh(zone)
    return zone


@router.get("/alerts", response_model=list[GeofenceAlertOut])
def list_alerts(
    session: SessionDep,
    _: AdminOrStaff,
    limit: int = Query(default=30, ge=1, le=100),
) -> list[GeofenceAlert]:
    return list(
        session.exec(
            select(GeofenceAlert)
            .order_by(GeofenceAlert.created_at.desc())
            .limit(limit)
        ).all()
    )


@router.post(
    "/alerts",
    response_model=GeofenceAlertOut,
    status_code=status.HTTP_201_CREATED,
)
def create_alert(
    payload: GeofenceAlertCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> GeofenceAlert:
    if payload.vehicle_id is not None and session.get(Vehicle, payload.vehicle_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")
    if payload.zone_id is not None and session.get(GeofenceZone, payload.zone_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Geofence not found")
    alert = GeofenceAlert(**payload.model_dump())
    session.add(alert)
    session.commit()
    session.refresh(alert)
    return alert


@router.get("/alerts/{alert_id}", response_model=GeofenceAlertOut)
def get_alert(alert_id: int, session: SessionDep, _: AdminOrStaff) -> GeofenceAlert:
    alert = session.get(GeofenceAlert, alert_id)
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return alert


@router.patch("/alerts/{alert_id}/acknowledge", response_model=GeofenceAlertOut)
def acknowledge_alert(
    alert_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> GeofenceAlert:
    alert = session.get(GeofenceAlert, alert_id)
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    if alert.status != "acknowledged":
        alert.status = "acknowledged"
        alert.acknowledged_at = datetime.now(timezone.utc)
        session.add(alert)
        session.commit()
        session.refresh(alert)
    return alert


@router.get("/telemetry")
def list_telemetry(session: SessionDep, _: AdminOrStaff) -> list[dict[str, object]]:
    return build_vehicle_telemetry(session)


@router.post("/vehicles/{vehicle_id}/immobilizer")
def toggle_vehicle_immobilizer(
    vehicle_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> dict[str, int | bool]:
    vehicle = session.exec(
        select(Vehicle).where(Vehicle.id == vehicle_id).with_for_update()
    ).first()
    if vehicle is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")
    active_trip = session.exec(
        select(Booking.id)
        .where(Booking.vehicle_id == vehicle_id, Booking.status == "on_trip")
        .with_for_update()
    ).first()
    vehicle_moving = vehicle.status.lower().replace("-", "_") in {"on_trip", "moving", "in_transit"}
    if (vehicle_moving or active_trip is not None) and not vehicle.immobilized:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An on-trip vehicle cannot be immobilized while it may be moving",
        )
    vehicle.immobilized = not vehicle.immobilized
    session.add(vehicle)
    session.commit()
    session.refresh(vehicle)
    return {"vehicle_id": vehicle_id, "immobilized": vehicle.immobilized}
