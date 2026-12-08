import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from jose import JWTError, jwt
from sqlmodel import Session, select

from app.api import (
    ai_planner,
    assets,
    auth,
    bookings,
    compliance,
    corporate,
    files,
    geofence,
    kyc,
    staff,
    vehicles,
)
from app.api.routes.health import router as health_router
from app.core.config import settings
from app.core.database import create_db_and_tables, engine
from app.models.fleet import Vehicle
from app.models.staff import StaffMember
from app.models.user import User


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title=settings.PROJECT_NAME, version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(vehicles.router, prefix=settings.API_V1_PREFIX)
app.include_router(geofence.router, prefix=settings.API_V1_PREFIX)
app.include_router(staff.router, prefix=settings.API_V1_PREFIX)
app.include_router(assets.router, prefix=settings.API_V1_PREFIX)
app.include_router(bookings.router, prefix=settings.API_V1_PREFIX)
app.include_router(compliance.router, prefix=settings.API_V1_PREFIX)
app.include_router(ai_planner.router, prefix=settings.API_V1_PREFIX)
app.include_router(kyc.router, prefix=settings.API_V1_PREFIX)
app.include_router(corporate.router, prefix=settings.API_V1_PREFIX)
app.include_router(files.router)


@app.websocket(f"{settings.API_V1_PREFIX}/geofence/ws")
async def geofence_telemetry_socket(websocket: WebSocket) -> None:
    token = websocket.query_params.get("access_token")
    if not token:
        await websocket.close(code=1008)
        return
    try:
        claims = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = int(claims.get("sub", ""))
    except (JWTError, ValueError):
        await websocket.close(code=1008)
        return

    with Session(engine) as session:
        user = session.get(User, user_id)
        if user is None or user.role not in {"admin", "staff"}:
            await websocket.close(code=1008)
            return

    await websocket.accept()
    try:
        while True:
            with Session(engine) as session:
                vehicles = session.exec(select(Vehicle).order_by(Vehicle.id)).all()
                telemetry = [
                    {
                        "vehicle_id": vehicle.id,
                        "name": vehicle.name,
                        "plate_number": vehicle.plate_number,
                        "status": vehicle.status,
                        "latitude": vehicle.latitude,
                        "longitude": vehicle.longitude,
                        "location": vehicle.location,
                    }
                    for vehicle in vehicles
                ]
            await websocket.send_json({"type": "telemetry_snapshot", "vehicles": telemetry})
            try:
                await asyncio.wait_for(websocket.receive_text(), timeout=10)
            except asyncio.TimeoutError:
                pass
    except WebSocketDisconnect:
        return


@app.websocket(f"{settings.API_V1_PREFIX}/staff/ws")
async def staff_roster_socket(websocket: WebSocket) -> None:
    token = websocket.query_params.get("access_token")
    if not token:
        await websocket.close(code=1008)
        return
    try:
        claims = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = int(claims.get("sub", ""))
    except (JWTError, ValueError):
        await websocket.close(code=1008)
        return

    with Session(engine) as session:
        user = session.get(User, user_id)
        if user is None or user.role not in {"admin", "staff"}:
            await websocket.close(code=1008)
            return

    await websocket.accept()
    try:
        while True:
            with Session(engine) as session:
                staff_members = session.exec(
                    select(StaffMember).where(StaffMember.active.is_(True)).order_by(StaffMember.full_name)
                ).all()
                roster = [
                    {
                        "id": member.id,
                        "employee_no": member.employee_no,
                        "full_name": member.full_name,
                        "role_type": member.role_type,
                        "status": member.status,
                        "email": member.email,
                        "phone": member.phone,
                        "base_salary_pkr": str(member.base_salary_pkr),
                        "trip_bonus_pkr": str(member.trip_bonus_pkr),
                        "shift_name": member.shift_name,
                        "shift_start": member.shift_start,
                        "shift_end": member.shift_end,
                        "vehicle_id": member.vehicle_id,
                        "trip_id": member.trip_id,
                        "active": member.active,
                    }
                    for member in staff_members
                ]
            await websocket.send_json({"type": "staff_snapshot", "staff": roster})
            try:
                await asyncio.wait_for(websocket.receive_text(), timeout=10)
            except asyncio.TimeoutError:
                pass
    except WebSocketDisconnect:
        return

uploads_dir = Path(__file__).resolve().parents[1] / "uploads"
uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")
