from datetime import datetime
import math
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class GeofenceZoneCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    zone_type: str = Field(default="Polygon", max_length=32)
    zone_kind: Literal["allowed", "restricted"] = "allowed"
    coordinates: list[list[float]]
    max_speed_kmh: int = Field(default=50, gt=0)
    active: bool = True
    assigned_vehicles: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_boundary_size(self) -> "GeofenceZoneCreate":
        minimum = 2 if "linear" in self.zone_type.lower() or "route" in self.zone_type.lower() else 3
        if len(self.coordinates) < minimum:
            raise ValueError(f"This boundary type requires at least {minimum} points")
        return self

    @field_validator("coordinates")
    @classmethod
    def validate_coordinates(cls, coordinates: list[list[float]]) -> list[list[float]]:
        for point in coordinates:
            if (
                len(point) != 2
                or not all(math.isfinite(value) for value in point)
                or not -90 <= point[0] <= 90
                or not -180 <= point[1] <= 180
            ):
                raise ValueError("Boundary points must be valid latitude,longitude pairs")
        return coordinates


class GeofenceZoneUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    zone_type: str | None = Field(default=None, max_length=32)
    zone_kind: Literal["allowed", "restricted"] | None = None
    coordinates: list[list[float]] | None = None
    max_speed_kmh: int | None = Field(default=None, gt=0)
    active: bool | None = None
    assigned_vehicles: int | None = Field(default=None, ge=0)

    @field_validator("coordinates")
    @classmethod
    def validate_coordinates(
        cls, coordinates: list[list[float]] | None
    ) -> list[list[float]] | None:
        if coordinates is None:
            return None
        for point in coordinates:
            if (
                len(point) != 2
                or not all(math.isfinite(value) for value in point)
                or not -90 <= point[0] <= 90
                or not -180 <= point[1] <= 180
            ):
                raise ValueError("Boundary points must be valid latitude,longitude pairs")
        return coordinates


class GeofenceZoneOut(GeofenceZoneCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class GeofenceAlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    message: str
    severity: str
    status: Literal["open", "acknowledged"]
    vehicle_id: int | None
    zone_id: int | None
    created_at: datetime
    acknowledged_at: datetime | None


class GeofenceAlertCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    message: str = Field(default="", max_length=2000)
    severity: str = Field(default="warning", max_length=24)
    vehicle_id: int | None = None
    zone_id: int | None = None
