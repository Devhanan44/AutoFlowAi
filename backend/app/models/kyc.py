from datetime import date

from sqlmodel import Field, SQLModel


class KYCDocument(SQLModel, table=True):
    __tablename__ = "kyc_documents"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", unique=True, index=True)
    full_name: str | None = Field(default=None, max_length=150)
    cnic_number: str | None = Field(default=None, index=True, max_length=15)
    license_number: str | None = Field(default=None, max_length=64)
    license_expiry: date | None = Field(default=None)
    cnic_image_path: str
    license_image_path: str
    is_valid: bool = Field(default=False)
    is_verified: bool = Field(default=False, index=True)
    failure_reason: str | None = Field(default=None, max_length=255)
