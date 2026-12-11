from datetime import datetime, timezone
from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel


class GeofenceZone(SQLModel, table=True):
    __tablename__ = "geofence_zones"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(min_length=1, max_length=120, index=True)
    zone_type: str = Field(default="Polygon", max_length=32)
    zone_kind: str = Field(default="allowed", max_length=16)
    coordinates: list[list[float]] = Field(default_factory=list, sa_column=Column(JSON))
    max_speed_kmh: int = Field(default=50, gt=0)
    active: bool = Field(default=True, index=True)
    assigned_vehicles: int = Field(default=0, ge=0)


class GeofenceAlert(SQLModel, table=True):
    __tablename__ = "geofence_alerts"

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(min_length=1, max_length=160)
    message: str = Field(default="", max_length=2000)
    severity: str = Field(default="warning", max_length=24, index=True)
    status: str = Field(default="open", max_length=24, index=True)
    vehicle_id: int | None = Field(default=None, foreign_key="vehicles.id")
    zone_id: int | None = Field(default=None, foreign_key="geofence_zones.id")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)
    acknowledged_at: datetime | None = Field(default=None)
