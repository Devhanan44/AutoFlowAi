from decimal import Decimal

from sqlmodel import Field, SQLModel


class CorporateContract(SQLModel, table=True):
    __tablename__ = "corporate_contracts"

    id: int | None = Field(default=None, primary_key=True)
    company_name: str = Field(min_length=1, max_length=200)
    ntn_number: str = Field(unique=True, index=True, max_length=32)
    contact_user_id: int = Field(foreign_key="users.id", index=True)
    monthly_km_limit: int = Field(gt=0)
    extra_km_rate: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    is_active: bool = Field(default=True, index=True)
