from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings
from app.models import Booking, User, Vehicle

engine = create_engine(settings.sqlalchemy_database_url, pool_pre_ping=True)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(
        engine,
        tables=[User.__table__, Vehicle.__table__, Booking.__table__],
    )
