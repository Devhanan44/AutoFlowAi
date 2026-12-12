from collections.abc import Generator

from sqlalchemy import inspect, text
from sqlmodel import Session, SQLModel, create_engine, select

from app.core.config import settings
from app.core.security import hash_password
from app.models import (
    Booking,
    ComplianceAudit,
    ComplianceRenewal,
    CorporateContract,
    FleetAsset,
    GeofenceAlert,
    GeofenceZone,
    KYCDocument,
    MaintenanceWorkOrder,
    MaintenanceLog,
    PayrollRecord,
    SafetyAlert,
    SafetyScoreSnapshot,
    ScheduledReport,
    SparePart,
    SparePartDeduction,
    StaffMember,
    TrainingAssignment,
    User,
    Vehicle,
    VehicleInspection,
)

engine = create_engine(settings.sqlalchemy_database_url, pool_pre_ping=True)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(
        engine,
        tables=[
            User.__table__,
            Vehicle.__table__,
            FleetAsset.__table__,
            GeofenceZone.__table__,
            GeofenceAlert.__table__,
            StaffMember.__table__,
            VehicleInspection.__table__,
            SparePart.__table__,
            SparePartDeduction.__table__,
            MaintenanceLog.__table__,
            PayrollRecord.__table__,
            Booking.__table__,
            KYCDocument.__table__,
            MaintenanceWorkOrder.__table__,
            CorporateContract.__table__,
            SafetyAlert.__table__,
            ComplianceRenewal.__table__,
            TrainingAssignment.__table__,
            SafetyScoreSnapshot.__table__,
            ComplianceAudit.__table__,
            ScheduledReport.__table__,
        ],
    )
    new_columns = {
        "users": {"cnic_number": "VARCHAR(15)"},
        "bookings": {
            "mtag_amount": "NUMERIC(12, 2)",
            "challan_amount": "NUMERIC(12, 2)",
            "charge_reference": "VARCHAR(255)",
            "contract_pdf_url": "VARCHAR(512)",
            "start_odometer_km": "INTEGER",
            "end_odometer_km": "INTEGER",
        },
        "vehicles": {
            "location": "VARCHAR(255)",
            "operator_name": "VARCHAR(120)",
            "last_service_date": "DATE",
            "next_service_due": "DATE",
            "latitude": "FLOAT",
            "longitude": "FLOAT",
            "immobilized": "BOOLEAN NOT NULL DEFAULT FALSE",
        },
        "workshop_spare_parts": {"category": "VARCHAR(48) NOT NULL DEFAULT 'Other'"},
        "workshop_spare_part_deductions": {
            "vehicle_id": "INTEGER REFERENCES vehicles(id)",
            "unit_cost_pkr": "NUMERIC",
        },
        "geofence_zones": {"zone_kind": "VARCHAR(16) NOT NULL DEFAULT 'allowed'"},
    }
    inspector = inspect(engine)
    existing_columns = {
        table_name: {column["name"] for column in inspector.get_columns(table_name)}
        for table_name in new_columns
    }
    with engine.begin() as connection:
        for table_name, columns in new_columns.items():
            for column_name, column_type in columns.items():
                if column_name in existing_columns[table_name]:
                    continue
                if engine.dialect.name == "postgresql":
                    connection.execute(
                        text(
                            f"ALTER TABLE {table_name} ADD COLUMN IF NOT EXISTS "
                            f"{column_name} {column_type}"
                        )
                    )
                else:
                    connection.execute(
                        text(
                            f"ALTER TABLE {table_name} ADD COLUMN "
                            f"{column_name} {column_type}"
                        )
                    )
    ensure_bootstrap_admin()


def ensure_bootstrap_admin() -> None:
    email = settings.ADMIN_BOOTSTRAP_EMAIL.strip().lower()
    password = settings.ADMIN_BOOTSTRAP_PASSWORD
    if not email and not password:
        return
    if not email or not password:
        raise RuntimeError(
            "Set both ADMIN_BOOTSTRAP_EMAIL and ADMIN_BOOTSTRAP_PASSWORD "
            "to enable the initial administrator account."
        )
    if len(password) < 8:
        raise RuntimeError("ADMIN_BOOTSTRAP_PASSWORD must be at least 8 characters.")

    with Session(engine) as session:
        existing_user = session.exec(select(User).where(User.email == email)).first()
        if existing_user is not None:
            if existing_user.role not in {"admin", "staff"}:
                raise RuntimeError(
                    "The bootstrap email already belongs to a non-admin account."
                )
            return

        admin = User(
            full_name=settings.ADMIN_BOOTSTRAP_NAME.strip() or "Fleet Administrator",
            email=email,
            phone="Not provided",
            hashed_password=hash_password(password),
            role="admin",
        )
        session.add(admin)
        session.commit()
