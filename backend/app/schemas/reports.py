from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


DateRangeKey = Literal["7d", "30d", "90d", "6m", "ytd"]
ExportFormatType = Literal["PDF", "CSV"]


class ReportsKpiMetric(BaseModel):
    id: str
    label: str
    value: float
    formatted_value: str
    subtitle: str
    subtitle_tone: Literal["success", "muted"]
    sparkline: list[float]


class RevenueExpensePeriodPoint(BaseModel):
    period: str
    period_start: str
    rental_income: float
    b2b_leases: float
    operating_expenses: float


class SegmentBreakdownItem(BaseModel):
    id: Literal["retail", "b2b", "chauffeur"]
    label: str
    percent: float
    amount: float


class SegmentBreakdownOut(BaseModel):
    total_amount: float
    total_label: str
    segments: list[SegmentBreakdownItem]


class VehicleYieldOut(BaseModel):
    id: int
    vehicle: str
    plate: str
    category: str
    trips: int
    utilization: float
    gross_revenue: float
    net_profit: float
    status: str
    purchase_cost: float | None
    depreciation_rate: float | None
    annual_roi: float | None


class B2BContractSummaryOut(BaseModel):
    id: int
    client: str
    ntn_number: str
    vehicles: int
    period_billing: float
    utilization: float
    contract_status: str


class TollChallanLedgerOut(BaseModel):
    id: int
    date: str
    booking_code: str
    vehicle: str
    corridor: str
    category: str
    amount: float
    status: str


class ComplianceReportMeta(BaseModel):
    id: str
    title: str
    subtitle: str
    formats: list[ExportFormatType]
    icon: str


class ScheduledReportCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    report_type: str = Field(min_length=1, max_length=80)
    frequency: str = Field(min_length=1, max_length=64)
    export_format: ExportFormatType = "PDF"
    recipient_email: str = Field(min_length=3, max_length=255)
    next_run_date: date


class ScheduledReportOut(BaseModel):
    id: int
    title: str
    report_type: str
    frequency: str
    export_format: str
    recipient_email: str
    next_run_date: date
    active: bool
    created_at: datetime


class ReportsOverviewOut(BaseModel):
    date_range: DateRangeKey
    date_range_label: str
    start_date: date
    end_date: date
    kpis: list[ReportsKpiMetric]
    monthly_series: list[RevenueExpensePeriodPoint]
    segment_breakdown: SegmentBreakdownOut
    vehicle_yields: list[VehicleYieldOut]
    b2b_contracts: list[B2BContractSummaryOut]
    toll_challan_ledger: list[TollChallanLedgerOut]
    scheduled_reports: list[ScheduledReportOut]
    compliance_reports: list[ComplianceReportMeta]
    last_synced_at: datetime
