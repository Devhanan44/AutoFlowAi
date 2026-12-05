import re

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse
from sqlmodel import select

from app.api.deps import CurrentUser, SessionDep
from app.models.booking import Booking
from app.services.pdf_service import get_contract_pdf_path

router = APIRouter(tags=["private files"])
CONTRACT_FILENAME = re.compile(r"^contract_(AF-[A-F0-9]{6})\.pdf$")


@router.get("/uploads/pdfs/{filename}")
def download_contract_pdf(
    filename: str,
    session: SessionDep,
    current_user: CurrentUser,
) -> FileResponse:
    match = CONTRACT_FILENAME.fullmatch(filename)
    if match is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found",
        )
    booking = session.exec(
        select(Booking).where(Booking.booking_code == match.group(1))
    ).first()
    if booking is None or booking.contract_pdf_url != f"/uploads/pdfs/{filename}":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found",
        )
    if current_user.id != booking.user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You may only download your own rental agreement",
        )
    path = get_contract_pdf_path(booking.booking_code)
    if not path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The rental agreement file is missing",
        )
    return FileResponse(
        path,
        media_type="application/pdf",
        filename=path.name,
        headers={"Cache-Control": "private, no-store"},
    )
