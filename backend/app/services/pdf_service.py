import re
import unicodedata
from decimal import Decimal
from pathlib import Path

from fpdf import FPDF

from app.models.booking import Booking
from app.models.fleet import Vehicle
from app.models.kyc import KYCDocument
from app.models.user import User

BACKEND_DIR = Path(__file__).resolve().parents[2]
CONTRACT_DIR = BACKEND_DIR / "uploads" / "pdfs"


def get_contract_pdf_path(booking_code: str) -> Path:
    if not re.fullmatch(r"AF-[A-F0-9]{6}", booking_code):
        raise ValueError("Invalid booking code.")
    return CONTRACT_DIR / f"contract_{booking_code}.pdf"


def _pdf_text(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value))
    return text.encode("latin-1", errors="replace").decode("latin-1")


def _format_pkr(amount: Decimal) -> str:
    return f"PKR {amount:,.2f}"


class RentalAgreementPDF(FPDF):
    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", size=8)
        self.set_text_color(90, 90, 90)
        self.cell(0, 8, f"AutoFlow AI Enterprise ERP | Page {self.page_no()}", align="C")


def generate_rental_agreement(
    booking: Booking,
    customer: User,
    vehicle: Vehicle,
    kyc_document: KYCDocument,
) -> str:
    if booking.id is None:
        raise ValueError("Booking must be saved before generating an agreement.")
    if kyc_document.cnic_number is None:
        raise ValueError("A verified CNIC number is required for the agreement.")

    pdf = RentalAgreementPDF()
    pdf.set_title(_pdf_text(f"Rental Agreement {booking.booking_code}"))
    pdf.set_author("AutoFlow AI Enterprise ERP")
    pdf.set_margins(18, 18, 18)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(25, 55, 95)
    pdf.cell(0, 12, "AUTOFLOW AI", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(35, 35, 35)
    pdf.cell(0, 9, "DIGITAL VEHICLE RENTAL AGREEMENT", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(5)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, _pdf_text(f"Booking Code: {booking.booking_code}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    sections = [
        (
            "CUSTOMER",
            [
                ("Full name", customer.full_name),
                ("CNIC", kyc_document.cnic_number),
            ],
        ),
        (
            "VEHICLE",
            [
                ("Vehicle", f"{vehicle.brand} {vehicle.name}"),
                ("Plate number", vehicle.plate_number),
                ("Chassis number", vehicle.chassis_no),
            ],
        ),
        (
            "RENTAL DETAILS",
            [
                ("Pickup date", booking.pickup_date.isoformat()),
                ("Return date", booking.return_date.isoformat()),
                ("Destination", booking.destination),
                ("Applied daily rate", _format_pkr(booking.daily_rate)),
                ("Security deposit", _format_pkr(booking.security_deposit)),
            ],
        ),
    ]
    for heading, rows in sections:
        pdf.set_fill_color(235, 241, 248)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 8, _pdf_text(heading), fill=True, new_x="LMARGIN", new_y="NEXT")
        for label, value in rows:
            pdf.set_font("Helvetica", "B", 9)
            pdf.cell(0, 6, _pdf_text(f"{label}:"), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", size=9)
            pdf.multi_cell(0, 6, _pdf_text(value))
        pdf.ln(2)

    terms = [
        "1. The renter accepts the vehicle in the condition recorded at handover and "
        "will return it on the agreed date, with keys and supplied accessories.",
        "2. The renter must hold a valid driving licence, obey applicable Pakistani "
        "traffic laws, and use the vehicle only for lawful purposes.",
        "3. The vehicle may not be sublet, transferred to an unauthorized driver, "
        "used for racing, or taken outside the agreed service area without written approval.",
        "4. The renter is responsible for fuel, tolls, parking, traffic penalties, "
        "and damage arising during the rental, subject to applicable law and the "
        "vehicle handover inspection.",
        "5. The security deposit is held against documented damage, unpaid charges, "
        "or late return and any remaining balance is refunded after inspection and "
        "settlement.",
        "6. Any extension must be approved by AutoFlow AI before the scheduled return. "
        "Late return charges may apply under the agreed tariff.",
        "7. The parties should retain this agreement and report accidents, theft, "
        "or mechanical issues promptly to the rental provider and relevant authorities.",
    ]
    pdf.set_fill_color(235, 241, 248)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 8, "TERMS AND CONDITIONS", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=8.5)
    for term in terms:
        pdf.multi_cell(0, 5, _pdf_text(term))
        pdf.ln(1)

    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(20, 85, 55)
    pdf.multi_cell(
        0,
        7,
        _pdf_text(
            f"Digitally Signed by {customer.full_name} | Verified via AI OCR KYC"
        ),
        border=1,
        align="C",
    )
    pdf.set_text_color(35, 35, 35)

    CONTRACT_DIR.mkdir(parents=True, exist_ok=True)
    pdf.output(str(get_contract_pdf_path(booking.booking_code)))
    return f"/uploads/pdfs/contract_{booking.booking_code}.pdf"
