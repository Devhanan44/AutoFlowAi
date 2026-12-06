from collections.abc import Generator

from sqlalchemy import inspect, text
from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings
from app.models import Booking, CorporateContract, FleetAsset, KYCDocument, User, Vehicle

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
            Booking.__table__,
            KYCDocument.__table__,
            CorporateContract.__table__,
        ],
    )
    existing_columns = {
        table_name: {column["name"] for column in inspect(engine).get_columns(table_name)}
        for table_name in ("users", "bookings", "vehicles")
    }
    new_columns = {
        "users": {"cnic_number": "VARCHAR(15)"},
        "bookings": {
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
        },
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
