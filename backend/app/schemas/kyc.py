from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class KYCExtractedData(BaseModel):
    full_name: str | None
    cnic_number: str | None = Field(
        default=None,
        pattern=r"^\d{5}-\d{7}-\d$",
    )
    license_number: str | None
    license_expiry: date | None
    is_valid: bool


class KYCStatusResponse(KYCExtractedData):
    model_config = ConfigDict(from_attributes=True)

    is_verified: bool
    failure_reason: str | None = None


class ContractDownloadResponse(BaseModel):
    download_url: str
