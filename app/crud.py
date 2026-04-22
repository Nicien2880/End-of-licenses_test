from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import License
from .schemas import LicenseCreate
from .settings import get_settings


def calculate_status(end_date: date, warning_days: int | None = None) -> str:
    settings = get_settings()
    today = date.today()
    days_left = (end_date - today).days

    if days_left < 0:
        return "expired"
    if days_left <= settings.urgent_days:
        return "urgent"
    if days_left <= settings.critical_days:
        return "critical"
    effective_warning_days = warning_days if warning_days is not None else settings.warning_days
    if days_left <= effective_warning_days:
        return "warning"
    return "active"


def refresh_all_statuses(db: Session) -> None:
    licenses = db.scalars(select(License)).all()
    changed = False
    for item in licenses:
        new_status = calculate_status(item.end_date, item.warning_days)
        if item.status != new_status:
            item.status = new_status
            changed = True
    if changed:
        db.commit()


def get_all_licenses(db: Session) -> list[License]:
    refresh_all_statuses(db)
    stmt = select(License).order_by(License.end_date.asc(), License.product_name.asc())
    return list(db.scalars(stmt).all())


def get_expiring_licenses(db: Session, days: int) -> list[License]:
    refresh_all_statuses(db)
    today = date.today()
    stmt = select(License).where(License.end_date >= today).order_by(License.end_date.asc())
    items = list(db.scalars(stmt).all())
    return [item for item in items if item.days_left(today) <= days]


def create_license(db: Session, payload: LicenseCreate) -> License:
    obj = License(**payload.model_dump())
    obj.status = calculate_status(obj.end_date, obj.warning_days)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def seed_demo_data(db: Session) -> None:
    exists = db.scalar(select(License.id).limit(1))
    if exists:
        return

    demo_items = [
        License(
            product_name="Zabbix Support",
            license_type="support",
            target_system="zabbix-prod-01",
            owner_name="Infra Team",
            vendor_name="Zabbix",
            end_date=date.today().replace(year=date.today().year + 1),
            warning_days=60,
            contract_number="SUP-2026-001",
            comment="Продление через партнёра",
            status="active",
        ),
        License(
            product_name="Vinteo MCU",
            license_type="subscription",
            target_system="vinteo-core",
            owner_name="Video Team",
            vendor_name="Vinteo",
            end_date=date.today().replace(month=min(date.today().month, 12)),
            warning_days=45,
            contract_number="VIN-2026-014",
            comment="Нужно уточнять количество лицензий",
            status="warning",
        ),
        License(
            product_name="SSL wildcard *.example.local",
            license_type="certificate",
            target_system="nginx-gateway",
            owner_name="Web Team",
            vendor_name="Internal CA",
            end_date=date.today(),
            warning_days=30,
            contract_number="CERT-INT-77",
            auto_renew=True,
            comment="Проверить автоперевыпуск",
            status="urgent",
        ),
    ]

    for item in demo_items:
        item.status = calculate_status(item.end_date, item.warning_days)
        db.add(item)

    db.commit()
