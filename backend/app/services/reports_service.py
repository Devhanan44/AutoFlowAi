import csv
import io
import unicodedata
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from fpdf import FPDF
from sqlmodel import Session, select

from app.models.booking import Booking
from app.models.corporate import CorporateContract
from app.models.fleet import Vehicle
from app.models.reports import ScheduledReport
from app.models.staff import MaintenanceLog, SparePartDeduction
from app.schemas.reports import (
    B2BContractSummaryOut,
    ComplianceReportMeta,
    DateRangeKey,
    RevenueExpensePeriodPoint,
    ReportsKpiMetric,
    ReportsOverviewOut,
    ScheduledReportOut,
    SegmentBreakdownItem,
    SegmentBreakdownOut,
    TollChallanLedgerOut,
    VehicleYieldOut,
)

BILLABLE_STATUSES = {"approved", "on_trip", "completed"}

DATE_RANGE_LABELS: dict[DateRangeKey, str] = {
    "7d": "Last 7 Days",
    "30d": "Last 30 Days",
    "90d": "Last 90 Days",
    "6m": "Last 6 Months",
    "ytd": "Year to Date",
}

COMPLIANCE_REPORT_META = [
    ComplianceReportMeta(
        id="gst-fbr-tax",
        title="Booking Value Summary (Tax Rates Not Configured)",
        subtitle="Booking value by segment; tax rates and amounts are not configured",
        formats=["PDF", "CSV"],
        icon="tax",
    ),
    ComplianceReportMeta(
        id="b2b-billing-ledger",
        title="B2B Corporate Booking Value Summary",
        subtitle="Recorded booking value by corporate contract",
        formats=["PDF", "CSV"],
        icon="ledger",
    ),
    ComplianceReportMeta(
        id="mtag-toll-challan",
        title="M-Tag Highway Toll & Challan Audit",
        subtitle="Recorded toll and e-challan charges by booking",
        formats=["PDF"],
        icon="toll",
    ),
    ComplianceReportMeta(
        id="workshop-parts-fuel",
        title="Workshop Parts & Operating Expense Sheet",
        subtitle="Maintenance job costs and priced spare part deductions",
        formats=["CSV"],
        icon="sheet",
    ),
]


def resolve_date_window(range_key: DateRangeKey, today: date | None = None) -> tuple[date, date]:
    end_date = today or date.today()
    if range_key == "7d":
        return end_date - timedelta(days=6), end_date
    if range_key == "30d":
        return end_date - timedelta(days=29), end_date
    if range_key == "90d":
        return end_date - timedelta(days=89), end_date
    if range_key == "6m":
        return end_date - timedelta(days=182), end_date
    return date(end_date.year, 1, 1), end_date


def _format_pkr(amount: float) -> str:
    return f"PKR {round(amount):,}"


def _format_compact_pkr(amount: float) -> str:
    if amount >= 1_000_000:
        return f"PKR {amount / 1_000_000:.2f}M"
    if amount >= 1_000:
        return f"PKR {amount / 1_000:.1f}K"
    return f"PKR {round(amount):,}"


def _map_vehicle_status(status_value: str) -> str:
    normalized = (status_value or "").strip().lower()
    if normalized == "on_trip":
        return "On Trip"
    if normalized == "maintenance":
        return "Maintenance"
    if normalized == "inactive":
        return "Inactive"
    return "Available"


def _to_float(value: Decimal | float | int | None) -> float:
    if value is None:
        return 0.0
    return float(value)


def _unique_booking_days(
    bookings: list[Booking],
    win_start: date,
    win_end: date,
) -> int:
    intervals = sorted(
        (max(booking.pickup_date, win_start), min(booking.return_date, win_end))
        for booking in bookings
        if max(booking.pickup_date, win_start) <= min(booking.return_date, win_end)
    )
    if not intervals:
        return 0

    total_days = 0
    current_start, current_end = intervals[0]
    for next_start, next_end in intervals[1:]:
        if next_start <= current_end + timedelta(days=1):
            current_end = max(current_end, next_end)
            continue
        total_days += (current_end - current_start).days + 1
        current_start, current_end = next_start, next_end
    return total_days + (current_end - current_start).days + 1


def _bucket_series(
    values_by_date: list[tuple[date, float]],
    start_date: date,
    end_date: date,
    buckets: int = 7,
) -> list[float]:
    total_days = max(1, (end_date - start_date).days + 1)
    series = [0.0] * buckets
    for item_date, val in values_by_date:
        if item_date < start_date or item_date > end_date:
            continue
        offset = (item_date - start_date).days
        idx = min(buckets - 1, int((offset / total_days) * buckets))
        series[idx] += val
    return [round(v, 2) for v in series]


def build_reports_overview(session: Session, range_key: DateRangeKey) -> ReportsOverviewOut:
    start_date, end_date = resolve_date_window(range_key)
    window_days = max(1, (end_date - start_date).days + 1)
    prev_end = start_date - timedelta(days=1)
    prev_start = prev_end - timedelta(days=window_days - 1)

    vehicles = list(session.exec(select(Vehicle).order_by(Vehicle.id)).all())
    bookings = list(session.exec(select(Booking).order_by(Booking.id.desc())).all())
    contracts = list(session.exec(select(CorporateContract).order_by(CorporateContract.id)).all())
    maintenance_logs = list(session.exec(select(MaintenanceLog)).all())
    part_deductions = list(session.exec(select(SparePartDeduction)).all())
    scheduled_rows = list(
        session.exec(select(ScheduledReport).order_by(ScheduledReport.created_at.desc())).all()
    )

    vehicles_by_id = {v.id: v for v in vehicles if v.id is not None}

    billable_bookings = [b for b in bookings if b.status in BILLABLE_STATUSES]
    window_bookings = [
        b for b in billable_bookings if start_date <= b.pickup_date <= end_date
    ]
    prev_bookings = [
        b for b in billable_bookings if prev_start <= b.pickup_date <= prev_end
    ]

    gross_revenue = sum(_to_float(b.total_price) for b in window_bookings)
    prev_gross_revenue = sum(_to_float(b.total_price) for b in prev_bookings)

    if prev_gross_revenue > 0:
        rev_delta_pct = ((gross_revenue - prev_gross_revenue) / prev_gross_revenue) * 100
        gross_delta_text = f"{rev_delta_pct:+.1f}% vs prior {window_days} days"
        gross_delta_tone = "success" if rev_delta_pct >= 0 else "muted"
    elif gross_revenue > 0:
        gross_delta_text = f"{len(window_bookings)} billable bookings in selected window"
        gross_delta_tone = "success"
    else:
        gross_delta_text = "No billable bookings in selected window"
        gross_delta_tone = "muted"

    window_maintenance_logs = [
        log for log in maintenance_logs if start_date <= log.created_at.date() <= end_date
    ]
    window_deductions = [
        ded for ded in part_deductions if start_date <= ded.created_at.date() <= end_date
    ]

    maintenance_cost = sum(_to_float(log.cost_pkr) for log in window_maintenance_logs)
    parts_cost = sum(
        ded.quantity * _to_float(ded.unit_cost_pkr)
        for ded in window_deductions
        if ded.unit_cost_pkr is not None
    )
    toll_challan_cost = sum(
        _to_float(b.mtag_amount) + _to_float(b.challan_amount)
        for b in bookings
        if start_date <= b.pickup_date <= end_date
    )
    maintenance_toll_total = maintenance_cost + parts_cost + toll_challan_cost
    net_profit = gross_revenue - maintenance_toll_total
    profit_margin = (net_profit / gross_revenue * 100) if gross_revenue > 0 else 0.0

    active_vehicles = [v for v in vehicles if (v.status or "").lower() != "inactive"]
    vehicle_utilizations: list[float] = []
    for vehicle in active_vehicles:
        vehicle_bookings = [b for b in billable_bookings if b.vehicle_id == vehicle.id]
        booked_days = _unique_booking_days(vehicle_bookings, start_date, end_date)
        util_pct = min(100.0, (booked_days / window_days) * 100.0)
        vehicle_utilizations.append(util_pct)

    avg_utilization = (
        round(sum(vehicle_utilizations) / len(vehicle_utilizations), 1)
        if vehicle_utilizations
        else 0.0
    )

    rev_spark = _bucket_series(
        [(b.pickup_date, _to_float(b.total_price)) for b in window_bookings],
        start_date,
        end_date,
    )
    cost_events = [
        (log.created_at.date(), _to_float(log.cost_pkr))
        for log in window_maintenance_logs
    ] + [
        (ded.created_at.date(), ded.quantity * _to_float(ded.unit_cost_pkr))
        for ded in window_deductions
        if ded.unit_cost_pkr is not None
    ] + [
        (b.pickup_date, _to_float(b.mtag_amount) + _to_float(b.challan_amount))
        for b in bookings
        if start_date <= b.pickup_date <= end_date
        and (_to_float(b.mtag_amount) + _to_float(b.challan_amount)) > 0
    ]
    cost_spark = _bucket_series(cost_events, start_date, end_date)
    profit_spark = [round(r - c, 2) for r, c in zip(rev_spark, cost_spark)]

    util_spark = []
    total_active_count = max(1, len(active_vehicles))
    for i in range(7):
        day_offset = int((i / 6) * max(0, window_days - 1))
        sample_day = start_date + timedelta(days=day_offset)
        busy_vehicles = {
            b.vehicle_id
            for b in billable_bookings
            if b.pickup_date <= sample_day <= b.return_date
        }
        util_spark.append(round((len(busy_vehicles) / total_active_count) * 100.0, 1))

    kpis = [
        ReportsKpiMetric(
            id="gross-revenue",
            label="Recorded Booking Value",
            value=round(gross_revenue, 2),
            formatted_value=_format_pkr(gross_revenue),
            subtitle=gross_delta_text,
            subtitle_tone=gross_delta_tone,
            sparkline=rev_spark,
        ),
        ReportsKpiMetric(
            id="net-profit",
            label="Booking Value After Recorded Costs",
            value=round(net_profit, 2),
            formatted_value=_format_pkr(net_profit),
            subtitle=f"{profit_margin:.1f}% after tracked workshop, parts, tolls & challans",
            subtitle_tone="muted",
            sparkline=profit_spark,
        ),
        ReportsKpiMetric(
            id="fleet-utilization",
            label="Average Fleet Utilization",
            value=avg_utilization,
            formatted_value=f"{avg_utilization:.1f}%",
            subtitle=f"Across {len(active_vehicles)} active vehicle{'s' if len(active_vehicles) != 1 else ''}",
            subtitle_tone="muted",
            sparkline=util_spark,
        ),
        ReportsKpiMetric(
            id="maintenance-tolls",
            label="Maintenance & Toll Costs",
            value=round(maintenance_toll_total, 2),
            formatted_value=_format_pkr(maintenance_toll_total),
            subtitle="Recorded workshop, priced parts, M-Tag & challans; other costs are not tracked",
            subtitle_tone="muted",
            sparkline=cost_spark,
        ),
    ]

    monthly_series: list[RevenueExpensePeriodPoint] = []
    for index in range(7):
        bucket_start = start_date + timedelta(days=(index * window_days) // 7)
        bucket_end = start_date + timedelta(days=(((index + 1) * window_days) // 7) - 1)
        if index == 6:
            bucket_end = end_date

        def in_bucket(item_date: date) -> bool:
            return bucket_start <= item_date <= bucket_end

        rental_income = sum(
            _to_float(b.total_price)
            for b in window_bookings
            if in_bucket(b.pickup_date) and b.corporate_contract_id is None
        )
        b2b_leases = sum(
            _to_float(b.total_price)
            for b in window_bookings
            if in_bucket(b.pickup_date) and b.corporate_contract_id is not None
        )
        bucket_maintenance = sum(
            _to_float(log.cost_pkr)
            for log in window_maintenance_logs
            if in_bucket(log.created_at.date())
        )
        bucket_parts = sum(
            ded.quantity * _to_float(ded.unit_cost_pkr)
            for ded in window_deductions
            if ded.unit_cost_pkr is not None and in_bucket(ded.created_at.date())
        )
        bucket_tolls = sum(
            _to_float(b.mtag_amount) + _to_float(b.challan_amount)
            for b in bookings
            if in_bucket(b.pickup_date)
        )
        monthly_series.append(
            RevenueExpensePeriodPoint(
                period=f"{bucket_start:%b} {bucket_start.day}",
                period_start=bucket_start.isoformat(),
                rental_income=round(rental_income, 2),
                b2b_leases=round(b2b_leases, 2),
                operating_expenses=round(bucket_maintenance + bucket_parts + bucket_tolls, 2),
            )
        )

    retail_amount = sum(
        _to_float(b.total_price)
        for b in window_bookings
        if b.corporate_contract_id is None and not b.with_driver
    )
    b2b_amount = sum(
        _to_float(b.total_price)
        for b in window_bookings
        if b.corporate_contract_id is not None
    )
    chauffeur_amount = sum(
        _to_float(b.total_price)
        for b in window_bookings
        if b.corporate_contract_id is None and b.with_driver
    )
    segment_total = retail_amount + b2b_amount + chauffeur_amount

    def _pct(part: float) -> float:
        return round((part / segment_total) * 100.0, 1) if segment_total > 0 else 0.0

    segment_breakdown = SegmentBreakdownOut(
        total_amount=round(segment_total, 2),
        total_label=_format_compact_pkr(segment_total),
        segments=[
            SegmentBreakdownItem(
                id="retail",
                label="Retail Self-Drive",
                percent=_pct(retail_amount),
                amount=round(retail_amount, 2),
            ),
            SegmentBreakdownItem(
                id="b2b",
                label="B2B Corporate Leases",
                percent=_pct(b2b_amount),
                amount=round(b2b_amount, 2),
            ),
            SegmentBreakdownItem(
                id="chauffeur",
                label="Chauffeur & Tours",
                percent=_pct(chauffeur_amount),
                amount=round(chauffeur_amount, 2),
            ),
        ],
    )

    vehicle_yields: list[VehicleYieldOut] = []
    for vehicle in vehicles:
        if vehicle.id is None:
            continue
        v_bookings = [b for b in window_bookings if b.vehicle_id == vehicle.id]
        v_booked_days = _unique_booking_days(v_bookings, start_date, end_date)
        v_util = round(min(100.0, (v_booked_days / window_days) * 100.0), 1)
        v_gross = sum(_to_float(b.total_price) for b in v_bookings)
        v_maint = sum(
            _to_float(log.cost_pkr)
            for log in window_maintenance_logs
            if log.vehicle_id == vehicle.id
        )
        v_parts = sum(
            ded.quantity * _to_float(ded.unit_cost_pkr)
            for ded in window_deductions
            if ded.vehicle_id == vehicle.id and ded.unit_cost_pkr is not None
        )
        v_tolls = sum(
            _to_float(b.mtag_amount) + _to_float(b.challan_amount)
            for b in bookings
            if b.vehicle_id == vehicle.id and start_date <= b.pickup_date <= end_date
        )
        v_net = v_gross - (v_maint + v_parts + v_tolls)
        vehicle_yields.append(
            VehicleYieldOut(
                id=vehicle.id,
                vehicle=f"{vehicle.brand} {vehicle.name}".strip(),
                plate=vehicle.plate_number,
                category=vehicle.category,
                trips=len(v_bookings),
                utilization=v_util,
                gross_revenue=round(v_gross, 2),
                net_profit=round(v_net, 2),
                status=_map_vehicle_status(vehicle.status),
                purchase_cost=None,
                depreciation_rate=None,
                annual_roi=None,
            )
        )
    vehicle_yields.sort(key=lambda item: (item.gross_revenue, item.utilization), reverse=True)

    b2b_contracts: list[B2BContractSummaryOut] = []
    for contract in contracts:
        if contract.id is None:
            continue
        c_bookings = [b for b in window_bookings if b.corporate_contract_id == contract.id]
        c_vehicle_ids = {b.vehicle_id for b in c_bookings}
        c_billing = sum(_to_float(b.total_price) for b in c_bookings)
        c_booked_days = _unique_booking_days(c_bookings, start_date, end_date)
        c_denom = max(1, len(c_vehicle_ids)) * window_days
        c_util = round(min(100.0, (c_booked_days / c_denom) * 100.0), 1) if c_bookings else 0.0
        b2b_contracts.append(
            B2BContractSummaryOut(
                id=contract.id,
                client=contract.company_name,
                ntn_number=contract.ntn_number,
                vehicles=len(c_vehicle_ids),
                period_billing=round(c_billing, 2),
                utilization=c_util,
                contract_status="Active" if contract.is_active else "Inactive",
            )
        )

    toll_challan_ledger: list[TollChallanLedgerOut] = []
    for booking in bookings:
        if booking.id is None or not start_date <= booking.pickup_date <= end_date:
            continue
        mtag = _to_float(booking.mtag_amount)
        challan = _to_float(booking.challan_amount)
        total_charge = mtag + challan
        if total_charge <= 0:
            continue
        if mtag > 0 and challan > 0:
            charge_type = "M-Tag & E-Challan"
        elif mtag > 0:
            charge_type = "M-Tag Toll"
        else:
            charge_type = "E-Challan"
        v = vehicles_by_id.get(booking.vehicle_id)
        vehicle_label = f"{v.brand} {v.name} ({v.plate_number})" if v else f"Vehicle #{booking.vehicle_id}"
        toll_challan_ledger.append(
            TollChallanLedgerOut(
                id=booking.id,
                date=booking.pickup_date.isoformat(),
                booking_code=booking.booking_code,
                vehicle=vehicle_label,
                corridor=booking.destination,
                category=charge_type,
                amount=round(total_charge, 2),
                status=booking.status.replace("_", " ").title(),
            )
        )
    toll_challan_ledger.sort(key=lambda item: item.date, reverse=True)

    scheduled_out = [
        ScheduledReportOut(
            id=row.id,
            title=row.title,
            report_type=row.report_type,
            frequency=row.frequency,
            export_format=row.export_format,
            recipient_email=row.recipient_email,
            next_run_date=row.next_run_date,
            active=row.active,
            created_at=row.created_at,
        )
        for row in scheduled_rows
        if row.id is not None
    ]

    return ReportsOverviewOut(
        date_range=range_key,
        date_range_label=DATE_RANGE_LABELS[range_key],
        start_date=start_date,
        end_date=end_date,
        kpis=kpis,
        monthly_series=monthly_series,
        segment_breakdown=segment_breakdown,
        vehicle_yields=vehicle_yields,
        b2b_contracts=b2b_contracts,
        toll_challan_ledger=toll_challan_ledger,
        scheduled_reports=scheduled_out,
        compliance_reports=COMPLIANCE_REPORT_META,
        last_synced_at=datetime.now(timezone.utc),
    )


def _build_export_sections(
    overview: ReportsOverviewOut,
    report_id: str,
    sections_filter: list[str] | None = None,
) -> tuple[str, str, list[tuple[str, list[str], list[list[str]]]]]:
    subtitle = (
        f"Window: {overview.date_range_label} "
        f"({overview.start_date.isoformat()} to {overview.end_date.isoformat()})"
    )

    if report_id == "gst-fbr-tax":
        tax_rows = []
        for seg in overview.segment_breakdown.segments:
            tax_rows.append(
                [
                    seg.label,
                    _format_pkr(seg.amount),
                    "Not configured",
                    "Not calculated",
                    "Tax rules are not configured",
                ]
            )
        return (
            "Booking Value Summary - Tax Rates Not Configured",
            subtitle,
            [
                (
                    "Booking Value by Segment",
                    ["Segment", "Booking Value", "Configured Tax Rate", "Tax Amount", "Source"],
                    tax_rows
                    or [
                        [
                            "No booking value recorded",
                            "PKR 0",
                            "Not configured",
                            "Not calculated",
                            "No tax rules configured",
                        ]
                    ],
                )
            ],
        )

    if report_id == "b2b-billing-ledger":
        rows = [
            [
                c.client,
                c.ntn_number,
                str(c.vehicles),
                _format_pkr(c.period_billing),
                f"{c.utilization:.1f}%",
                c.contract_status,
            ]
            for c in overview.b2b_contracts
        ]
        return (
            "B2B Corporate Booking Value Summary",
            subtitle,
            [
                (
                    "Corporate Contracts by Booking Value",
                    ["Company", "NTN", "Vehicles", "Period Booking Value", "Utilization", "Status"],
                    rows or [["No active corporate contracts", "-", "0", "PKR 0", "0.0%", "-"]],
                )
            ],
        )

    if report_id == "mtag-toll-challan":
        rows = [
            [
                t.date,
                t.booking_code,
                t.vehicle,
                t.corridor,
                t.category,
                _format_pkr(t.amount),
                t.status,
            ]
            for t in overview.toll_challan_ledger
        ]
        return (
            "M-Tag Highway Toll & Challan Audit",
            subtitle,
            [
                (
                    "Toll & E-Challan Charges",
                    ["Date", "Booking", "Vehicle", "Corridor", "Type", "Amount", "Status"],
                    rows or [["-", "-", "No toll or challan charges recorded", "-", "-", "PKR 0", "-"]],
                )
            ],
        )

    if report_id == "workshop-parts-fuel":
        rows = [
            [
                m.period_start,
                _format_pkr(m.rental_income),
                _format_pkr(m.b2b_leases),
                _format_pkr(m.operating_expenses),
            ]
            for m in overview.monthly_series
        ]
        return (
            "Workshop Parts & Operating Expense Sheet",
            subtitle,
            [
                (
                    "Booking Value & Recorded Costs by Period",
                    ["Period", "Retail Booking Value", "B2B Booking Value", "Workshop & Operating Expenses"],
                    rows,
                )
            ],
        )

    chosen = set(sections_filter or ["kpis", "revenue", "segments", "vehicles"])
    sections: list[tuple[str, list[str], list[list[str]]]] = []
    if "kpis" in chosen:
        sections.append(
            (
                "Executive KPI Summary",
                ["Metric", "Value", "Context"],
                [[k.label, k.formatted_value, k.subtitle] for k in overview.kpis],
            )
        )
    if "revenue" in chosen:
        sections.append(
            (
                "Booking Value vs. Recorded Costs by Period",
                ["Period", "Retail Booking Value", "B2B Booking Value", "Recorded Operating Expenses"],
                [
                    [
                        m.period_start,
                        _format_pkr(m.rental_income),
                        _format_pkr(m.b2b_leases),
                        _format_pkr(m.operating_expenses),
                    ]
                    for m in overview.monthly_series
                ],
            )
        )
    if "segments" in chosen:
        sections.append(
            (
                "Booking Value Breakdown by Segment",
                ["Segment", "Share", "Booking Value"],
                [
                    [s.label, f"{s.percent:.1f}%", _format_pkr(s.amount)]
                    for s in overview.segment_breakdown.segments
                ],
            )
        )
    if "vehicles" in chosen:
        sections.append(
            (
                "Vehicle Booking Value & Utilization",
                ["Vehicle", "Plate", "Category", "Trips", "Utilization", "Booking Value", "After Recorded Costs", "Status"],
                [
                    [
                        v.vehicle,
                        v.plate,
                        v.category,
                        str(v.trips),
                        f"{v.utilization:.1f}%",
                        _format_pkr(v.gross_revenue),
                        _format_pkr(v.net_profit),
                        v.status,
                    ]
                    for v in overview.vehicle_yields
                ]
                or [["No vehicles registered", "-", "-", "0", "0.0%", "PKR 0", "PKR 0", "-"]],
            )
        )
    return "AutoFlow AI - Fleet Booking & Operations Report", subtitle, sections


def generate_report_csv(
    overview: ReportsOverviewOut,
    report_id: str,
    sections_filter: list[str] | None = None,
) -> bytes:
    title, subtitle, sections = _build_export_sections(overview, report_id, sections_filter)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([title])
    writer.writerow([subtitle])
    writer.writerow([])
    for heading, headers, rows in sections:
        writer.writerow([heading])
        writer.writerow(headers)
        writer.writerows(rows)
        writer.writerow([])
    return buf.getvalue().encode("utf-8-sig")


def _pdf_safe(value: object) -> str:
    normalized = unicodedata.normalize("NFKD", str(value))
    return normalized.encode("latin-1", errors="replace").decode("latin-1")


def generate_report_pdf(
    overview: ReportsOverviewOut,
    report_id: str,
    sections_filter: list[str] | None = None,
) -> bytes:
    title, subtitle, sections = _build_export_sections(overview, report_id, sections_filter)
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_title(_pdf_safe(title))
    pdf.set_author("AutoFlow AI Fleet Operations Platform")
    pdf.set_margins(14, 14, 14)
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(16, 38, 79)
    pdf.cell(0, 9, _pdf_safe(title), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=9)
    pdf.set_text_color(100, 110, 128)
    pdf.cell(
        0,
        6,
        _pdf_safe(f"{subtitle} | Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}"),
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(4)

    usable_width = pdf.w - pdf.l_margin - pdf.r_margin
    for heading, headers, rows in sections:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(23, 32, 51)
        pdf.cell(0, 8, _pdf_safe(heading), new_x="LMARGIN", new_y="NEXT")

        col_count = max(1, len(headers))
        col_width = usable_width / col_count

        pdf.set_fill_color(240, 244, 250)
        pdf.set_font("Helvetica", "B", 8.5)
        for header in headers:
            pdf.cell(col_width, 7, _pdf_safe(header)[:28], border=1, fill=True)
        pdf.ln()

        pdf.set_font("Helvetica", size=8)
        for row in rows:
            for cell in row:
                pdf.cell(col_width, 6.5, _pdf_safe(cell)[:30], border=1)
            pdf.ln()
        pdf.ln(4)

    return bytes(pdf.output())
