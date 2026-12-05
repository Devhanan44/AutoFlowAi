from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.api.deps import SessionDep
from app.models.fleet import Vehicle
from app.schemas.ai import TripPlanResponse, TripPlannerRequest
from app.services.ai_service import recommend_trip_and_fare

router = APIRouter(prefix="/ai", tags=["AI trip planner"])


@router.post("/trip-planner", response_model=TripPlanResponse)
def plan_trip(payload: TripPlannerRequest, session: SessionDep) -> dict[str, object]:
    vehicles = session.exec(
        select(Vehicle).where(Vehicle.status != "maintenance")
    ).all()
    vehicle_data = [
        {
            "id": vehicle.id,
            "name": vehicle.name,
            "brand": vehicle.brand,
            "model_year": vehicle.model_year,
            "category": vehicle.category,
            "seats": vehicle.seats,
            "transmission": vehicle.transmission,
            "base_rate_per_day": str(vehicle.base_rate_per_day),
            "dynamic_rate_multiplier": str(vehicle.dynamic_rate_multiplier),
        }
        for vehicle in vehicles
    ]
    try:
        return recommend_trip_and_fare(payload.query, vehicle_data)
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error
