from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.api.deps import AdminOrStaff, SessionDep
from app.models.fleet import FleetAsset
from app.schemas.fleet_asset import FleetAssetCreate, FleetAssetUpdate

router = APIRouter(prefix="/assets", tags=["assets"])


@router.get("/", response_model=list[FleetAsset])
def list_assets(
    session: SessionDep,
    _: AdminOrStaff,
    status_filter: str | None = None,
    category: str | None = None,
) -> list[FleetAsset]:
    statement = select(FleetAsset)
    if status_filter:
        statement = statement.where(FleetAsset.status == status_filter)
    if category:
        statement = statement.where(FleetAsset.category == category)
    return list(session.exec(statement.order_by(FleetAsset.id)).all())


@router.post(
    "/",
    response_model=FleetAsset,
    status_code=status.HTTP_201_CREATED,
)
def create_asset(
    payload: FleetAssetCreate,
    session: SessionDep,
    _: AdminOrStaff,
) -> FleetAsset:
    asset_code = payload.asset_code.strip().upper()
    existing = session.exec(
        select(FleetAsset).where(FleetAsset.asset_code == asset_code)
    ).first()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An asset with this ID already exists",
        )
    asset = FleetAsset(**{**payload.model_dump(), "asset_code": asset_code})
    session.add(asset)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An asset with this ID already exists",
        ) from None
    session.refresh(asset)
    return asset


@router.get("/{asset_id}", response_model=FleetAsset)
def get_asset(
    asset_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> FleetAsset:
    asset = session.get(FleetAsset, asset_id)
    if asset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found",
        )
    return asset


@router.patch("/{asset_id}", response_model=FleetAsset)
def update_asset(
    asset_id: int,
    payload: FleetAssetUpdate,
    session: SessionDep,
    _: AdminOrStaff,
) -> FleetAsset:
    asset = session.get(FleetAsset, asset_id)
    if asset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found",
        )
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        if value is None and field in {"asset_code", "name", "category", "status"}:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be null",
            )
        if field == "asset_code" and isinstance(value, str):
            updates[field] = value.strip().upper()
    for field, value in updates.items():
        setattr(asset, field, value)
    session.add(asset)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An asset with this ID already exists",
        ) from None
    session.refresh(asset)
    return asset


@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(
    asset_id: int,
    session: SessionDep,
    _: AdminOrStaff,
) -> Response:
    asset = session.get(FleetAsset, asset_id)
    if asset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found",
        )
    session.delete(asset)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
