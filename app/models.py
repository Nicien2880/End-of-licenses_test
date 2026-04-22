from datetime import date

from sqlalchemy import Boolean, Date, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class License(Base):
    __tablename__ = "licenses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    license_type: Mapped[str] = mapped_column(String(100), nullable=False, default="subscription")
    target_system: Mapped[str] = mapped_column(String(255), nullable=False, default="-")
    owner_name: Mapped[str] = mapped_column(String(255), nullable=False, default="-")
    vendor_name: Mapped[str] = mapped_column(String(255), nullable=False, default="-")
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    warning_days: Mapped[int] = mapped_column(Integer, nullable=False, default=60)
    contract_number: Mapped[str | None] = mapped_column(String(255), nullable=True)
    cost: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(10), nullable=True, default="RUB")
    auto_renew: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="active", index=True)

    def days_left(self, today: date | None = None) -> int:
        today = today or date.today()
        return (self.end_date - today).days
