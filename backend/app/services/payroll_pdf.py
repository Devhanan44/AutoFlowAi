import re
import unicodedata
from decimal import Decimal
from pathlib import Path

from fpdf import FPDF

from app.models.staff import StaffMember

PDF_DIR = Path(__file__).resolve().parents[2] / "private" / "salary-slips"


def _safe_text(value: object) -> str:
    normalized = unicodedata.normalize("NFKD", str(value))
    return normalized.encode("latin-1", errors="replace").decode("latin-1")


def generate_salary_slip_pdf(
    staff: StaffMember,
    month: str,
    base_pay: Decimal,
    trip_bonus: Decimal,
    completed_trips: int,
) -> Path:
    if staff.id is None or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise ValueError("A saved staff member and valid payroll month are required.")

    pdf = FPDF()
    pdf.set_title(_safe_text(f"Salary slip - {staff.full_name} - {month}"))
    pdf.set_author("AutoFlow AI Fleet Operations")
    pdf.set_margins(18, 18, 18)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(22, 43, 76)
    pdf.cell(0, 12, "AUTOFLOW AI", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(35, 44, 58)
    pdf.cell(0, 9, "MONTHLY STAFF SALARY SLIP", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(8)

    details = [
        ("Employee", staff.full_name),
        ("Employee number", staff.employee_no),
        ("Role", staff.role_type.replace("_", " ").title()),
        ("Payroll month", month),
        ("Completed trips", str(completed_trips)),
    ]
    for label, value in details:
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(50, 8, _safe_text(label))
        pdf.set_font("Helvetica", size=10)
        pdf.cell(0, 8, _safe_text(value), new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)
    pdf.set_fill_color(235, 241, 248)
    for label, value in (
        ("Base salary", base_pay),
        ("Trip bonus", trip_bonus),
        ("Gross pay", base_pay + trip_bonus),
    ):
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(90, 10, _safe_text(label), fill=True)
        pdf.cell(0, 10, _safe_text(f"PKR {value:,.2f}"), fill=True, align="R", new_x="LMARGIN", new_y="NEXT")

    PDF_DIR.mkdir(parents=True, exist_ok=True)
    destination = PDF_DIR / f"salary-slip-{staff.id}-{month}.pdf"
    pdf.output(str(destination))
    return destination
