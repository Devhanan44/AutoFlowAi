from pydantic import BaseModel, Field


class TripPlannerRequest(BaseModel):
    query: str = Field(min_length=3, max_length=1000)


class TripPlanResponse(BaseModel):
    recommended_vehicle_id: int | None
    vehicle_name: str | None
    estimated_days: int
    estimated_distance_km: int
    estimated_fuel_pkr: float
    estimated_rental_pkr: float
    total_estimated_pkr: float
    reasoning: str
