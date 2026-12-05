from datetime import date
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, Response, UploadFile, status
from PIL import Image, UnidentifiedImageError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import select

from app.api.deps import CurrentUser, SessionDep
from app.models.booking import Booking
from app.models.fleet import Vehicle
from app.models.kyc import KYCDocument
from app.models.user import User
from app.schemas.kyc import ContractDownloadResponse, KYCStatusResponse
from app.services import pdf_service
from app.services.ai_service import extract_kyc_from_images

router = APIRouter(prefix="/kyc", tags=["KYC and rental agreements"])
BACKEND_DIR = Path(__file__).resolve().parents[2]
PRIVATE_KYC_DIR = BACKEND_DIR / "private" / "kyc"
MAX_IMAGE_BYTES = 8 * 1024 * 1024
MAX_IMAGE_PIXELS = 40_000_000
IMAGE_FORMATS = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}


async def _save_image(upload: UploadFile, image_kind: str) -> tuple[Path, str]:
    content = await upload.read(MAX_IMAGE_BYTES + 1)
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Each KYC image must be 8 MB or smaller",
        )
    try:
        with Image.open(BytesIO(content)) as image:
            image_format = image.format
            width, height = image.size
            if width * height > MAX_IMAGE_PIXELS:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail="KYC image dimensions exceed the supported limit",
                )
            image.verify()
    except (OSError, UnidentifiedImageError, Image.DecompressionBombError) as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Upload a valid JPEG, PNG, or WebP image",
        ) from error

    extension = IMAGE_FORMATS.get(image_format or "")
    if extension is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Upload a valid JPEG, PNG, or WebP image",
        )

    PRIVATE_KYC_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{image_kind}_{uuid4().hex}{extension}"
    path = PRIVATE_KYC_DIR / filename
    path.write_bytes(content)
    return path, f"private/kyc/{filename}"


def _remove_files(*paths: Path) -> None:
    for path in paths:
        if path.exists():
            path.unlink()


@router.post("/upload", response_model=KYCStatusResponse)
async def upload_kyc(
    session: SessionDep,
    current_user: CurrentUser,
    response: Response,
    cnic_image: UploadFile = File(...),
    license_image: UploadFile = File(...),
) -> KYCStatusResponse:
    response.headers["Cache-Control"] = "no-store"
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User account is missing its identifier",
        )
    cnic_path: Path | None = None
    cnic_relative_path: str | None = None
    license_path: Path | None = None
    license_relative_path: str | None = None
    try:
        cnic_path, cnic_relative_path = await _save_image(cnic_image, "cnic")
        license_path, license_relative_path = await _save_image(
            license_image,
            "license",
        )
    except (HTTPException, OSError):
        if cnic_path is not None:
            _remove_files(cnic_path)
        raise
    finally:
        await cnic_image.close()
        await license_image.close()

    if (
        cnic_path is None
        or cnic_relative_path is None
        or license_path is None
        or license_relative_path is None
    ):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="KYC images could not be saved",
        )

    try:
        extracted = extract_kyc_from_images(str(cnic_path), str(license_path))
    except RuntimeError as error:
        _remove_files(cnic_path, license_path)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    except ValueError as error:
        _remove_files(cnic_path, license_path)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error

    cnic_number = extracted.get("cnic_number")
    blacklisted_user: User | None = None
    if cnic_number:
        blacklisted_user = session.exec(
            select(User).where(
                User.cnic_number == cnic_number,
                User.is_blacklisted.is_(True),
            )
        ).first()
        if blacklisted_user is None:
            duplicate_user = session.exec(
                select(User).where(
                    User.cnic_number == cnic_number,
                    User.id != current_user.id,
                )
            ).first()
            duplicate_document = session.exec(
                select(KYCDocument).where(
                    KYCDocument.cnic_number == cnic_number,
                    KYCDocument.user_id != current_user.id,
                )
            ).first()
            if duplicate_user is not None or duplicate_document is not None:
                _remove_files(cnic_path, license_path)
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="This CNIC is already associated with another account",
                )

    license_expiry = extracted.get("license_expiry")
    if isinstance(license_expiry, str):
        license_expiry = date.fromisoformat(license_expiry)
    is_expired = license_expiry is None or license_expiry < date.today()
    is_blacklisted = current_user.is_blacklisted or (
        blacklisted_user is not None if cnic_number else False
    )
    failure_reasons: list[str] = []
    if not extracted.get("is_valid"):
        failure_reasons.append("Local OCR could not verify all required document fields")
    if is_expired:
        failure_reasons.append("Driver's licence is expired or has no readable expiry date")
    if is_blacklisted:
        failure_reasons.append("This CNIC is associated with a blacklisted user")
    is_verified = not failure_reasons

    document = session.exec(
        select(KYCDocument).where(KYCDocument.user_id == current_user.id)
    ).first()
    if document is None:
        document = KYCDocument(
            user_id=current_user.id,
            cnic_image_path=cnic_relative_path,
            license_image_path=license_relative_path,
        )
    document.full_name = extracted.get("full_name")
    document.cnic_number = cnic_number
    document.license_number = extracted.get("license_number")
    document.license_expiry = license_expiry
    document.cnic_image_path = cnic_relative_path
    document.license_image_path = license_relative_path
    document.is_valid = bool(extracted.get("is_valid")) and not is_expired
    document.is_verified = is_verified
    document.failure_reason = "; ".join(failure_reasons) or None
    if cnic_number:
        current_user.cnic_number = cnic_number
        session.add(current_user)
    session.add(document)

    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        _remove_files(cnic_path, license_path)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This KYC document conflicts with an existing CNIC record",
        ) from None
    except SQLAlchemyError:
        session.rollback()
        _remove_files(cnic_path, license_path)
        raise
    session.refresh(document)
    return KYCStatusResponse(
        full_name=document.full_name,
        cnic_number=document.cnic_number,
        license_number=document.license_number,
        license_expiry=document.license_expiry,
        is_valid=document.is_valid,
        is_verified=document.is_verified,
        failure_reason=document.failure_reason,
    )


@router.post(
    "/bookings/{booking_id}/generate-contract",
    response_model=ContractDownloadResponse,
)
def generate_booking_contract(
    booking_id: int,
    session: SessionDep,
    current_user: CurrentUser,
) -> ContractDownloadResponse:
    booking = session.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )
    if current_user.id != booking.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You may only generate an agreement for your own booking",
        )
    if current_user.role == "admin":
        customer = session.get(User, booking.user_id)
    else:
        customer = current_user
    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking customer not found",
        )
    if customer.is_blacklisted:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Blacklisted users cannot generate rental agreements",
        )
    if booking.status in {"cancelled", "completed"}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An agreement cannot be generated for a completed or cancelled booking",
        )

    kyc_document = session.exec(
        select(KYCDocument).where(KYCDocument.user_id == booking.user_id)
    ).first()
    if (
        kyc_document is None
        or not kyc_document.is_verified
        or kyc_document.license_expiry is None
        or kyc_document.license_expiry < date.today()
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A current, verified KYC document is required",
        )

    vehicle = session.get(Vehicle, booking.vehicle_id)
    if vehicle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking vehicle not found",
        )
    download_url = pdf_service.generate_rental_agreement(
        booking,
        customer,
        vehicle,
        kyc_document,
    )
    booking.contract_pdf_url = download_url
    booking.status = "approved"
    session.add(booking)
    try:
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        _remove_files(pdf_service.get_contract_pdf_path(booking.booking_code))
        raise
    return ContractDownloadResponse(download_url=download_url)


