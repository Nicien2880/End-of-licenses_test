from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field


class LicenseBase(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=255)
    license_type: str = "subscription"
    target_system: str = "-"
    owner_name: str = "-"
    vendor_name: str = "-"
    start_date: date | None = None
    end_date: date
    warning_days: int = 60
    contract_number: str | None = None
    cost: Decimal | None = None
    currency: str | None = "RUB"
    auto_renew: bool = False
    comment: str | None = None


class LicenseCreate(LicenseBase):
    pass


class LicenseRead(LicenseBase):
    id: int
    status: str
    days_left: int

    model_config = {"from_attributes": True}
