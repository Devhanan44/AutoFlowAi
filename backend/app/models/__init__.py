from app.models.booking import Booking
from app.models.compliance import (
    ComplianceAudit,
    ComplianceRenewal,
    SafetyAlert,
    SafetyScoreSnapshot,
    TrainingAssignment,
)
from app.models.corporate import CorporateContract
from app.models.fleet import FleetAsset, Vehicle
from app.models.geofence import GeofenceAlert, GeofenceZone
from app.models.kyc import KYCDocument
from app.models.maintenance import MaintenanceWorkOrder
from app.models.reports import ScheduledReport
from app.models.staff import (
    MaintenanceLog,
    PayrollRecord,
    SparePart,
    SparePartDeduction,
    StaffMember,
    VehicleInspection,
)
from app.models.user import User

__all__ = [
    "Booking",
    "ComplianceAudit",
    "ComplianceRenewal",
    "CorporateContract",
    "FleetAsset",
    "GeofenceAlert",
    "GeofenceZone",
    "KYCDocument",
    "MaintenanceWorkOrder",
    "MaintenanceLog",
    "PayrollRecord",
    "SafetyAlert",
    "SafetyScoreSnapshot",
    "ScheduledReport",
    "SparePart",
    "SparePartDeduction",
    "StaffMember",
    "TrainingAssignment",
    "User",
    "Vehicle",
    "VehicleInspection",
]