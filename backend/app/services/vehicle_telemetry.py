from sqlmodel import Session, select

from app.models.booking import Booking
from app.models.fleet import Vehicle
from app.models.staff import StaffMember, VehicleInspection


def build_vehicle_telemetry(session: Session) -> list[dict[str, object]]:
    vehicles = session.exec(select(Vehicle).order_by(Vehicle.id)).all()
    drivers = session.exec(
        select(StaffMember)
        .where(
            StaffMember.active.is_(True),
            StaffMember.role_type == "driver",
            StaffMember.vehicle_id.is_not(None),
        )
        .order_by(StaffMember.id)
    ).all()
    trips = session.exec(
        select(Booking)
        .where(Booking.status == "on_trip")
        .order_by(Booking.id.desc())
    ).all()
    inspections = session.exec(
        select(VehicleInspection).order_by(VehicleInspection.created_at.desc())
    ).all()

    driver_by_vehicle: dict[int, StaffMember] = {}
    for driver in drivers:
        if driver.vehicle_id is not None:
            driver_by_vehicle.setdefault(driver.vehicle_id, driver)

    trip_by_vehicle: dict[int, Booking] = {}
    for trip in trips:
        trip_by_vehicle.setdefault(trip.vehicle_id, trip)

    fuel_by_vehicle: dict[int, int] = {}
    for inspection in inspections:
        fuel_by_vehicle.setdefault(inspection.vehicle_id, inspection.fuel_percent)

    telemetry = []
    for vehicle in vehicles:
        driver = driver_by_vehicle.get(vehicle.id)
        trip = trip_by_vehicle.get(vehicle.id)
        telemetry.append(
            {
                "vehicle_id": vehicle.id,
                "name": vehicle.name,
                "model": f"{vehicle.brand} {vehicle.name}".strip(),
                "plate_number": vehicle.plate_number,
                "status": vehicle.status,
                "speed_kmh": None,
                "latitude": vehicle.latitude,
                "longitude": vehicle.longitude,
                "location": vehicle.location,
                "driver_name": driver.full_name if driver else vehicle.operator_name,
                "driver_phone": driver.phone if driver and driver.phone else None,
                "trip_id": driver.trip_id if driver and driver.trip_id is not None else (trip.id if trip else None),
                "route": trip.destination if trip else None,
                "fuel_percent": fuel_by_vehicle.get(vehicle.id),
                "battery_voltage": None,
                "immobilized": vehicle.immobilized,
            }
        )
    return telemetry
