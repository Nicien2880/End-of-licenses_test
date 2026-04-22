from datetime import date
from pathlib import Path

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from . import crud, schemas
from .database import Base, engine, get_db
from .settings import get_settings

settings = get_settings()
app = FastAPI(title=settings.app_name)

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

Base.metadata.create_all(bind=engine)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.on_event("startup")
def startup_seed() -> None:
    from .database import SessionLocal
    db = SessionLocal()
    try:
        crud.seed_demo_data(db)
    finally:
        db.close()


@app.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)):
    items = crud.get_all_licenses(db)
    today = date.today()

    stats = {
        "total": len(items),
        "expired": sum(1 for x in items if x.days_left(today) < 0),
        "expiring_30": sum(1 for x in items if 0 <= x.days_left(today) <= 30),
        "expiring_60": sum(1 for x in items if 0 <= x.days_left(today) <= 60),
    }

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "items": items,
            "stats": stats,
            "today": today,
            "app_name": settings.app_name,
        },
    )


@app.get("/api/licenses", response_model=list[schemas.LicenseRead])
def api_list_licenses(db: Session = Depends(get_db)):
    items = crud.get_all_licenses(db)
    result = []
    today = date.today()
    for item in items:
        result.append(
            schemas.LicenseRead(
                id=item.id,
                product_name=item.product_name,
                license_type=item.license_type,
                target_system=item.target_system,
                owner_name=item.owner_name,
                vendor_name=item.vendor_name,
                start_date=item.start_date,
                end_date=item.end_date,
                warning_days=item.warning_days,
                contract_number=item.contract_number,
                cost=item.cost,
                currency=item.currency,
                auto_renew=item.auto_renew,
                comment=item.comment,
                status=item.status,
                days_left=item.days_left(today),
            )
        )
    return result


@app.get("/api/licenses/expiring", response_model=list[schemas.LicenseRead])
def api_expiring_licenses(days: int = 30, db: Session = Depends(get_db)):
    items = crud.get_expiring_licenses(db, days)
    today = date.today()
    return [
        schemas.LicenseRead(
            id=item.id,
            product_name=item.product_name,
            license_type=item.license_type,
            target_system=item.target_system,
            owner_name=item.owner_name,
            vendor_name=item.vendor_name,
            start_date=item.start_date,
            end_date=item.end_date,
            warning_days=item.warning_days,
            contract_number=item.contract_number,
            cost=item.cost,
            currency=item.currency,
            auto_renew=item.auto_renew,
            comment=item.comment,
            status=item.status,
            days_left=item.days_left(today),
        )
        for item in items
    ]


@app.post("/licenses")
def create_license(
    product_name: str = Form(...),
    license_type: str = Form("subscription"),
    target_system: str = Form("-"),
    owner_name: str = Form("-"),
    vendor_name: str = Form("-"),
    start_date: str | None = Form(None),
    end_date: str = Form(...),
    warning_days: int = Form(60),
    contract_number: str | None = Form(None),
    comment: str | None = Form(None),
    db: Session = Depends(get_db),
):
    payload = schemas.LicenseCreate(
        product_name=product_name,
        license_type=license_type,
        target_system=target_system,
        owner_name=owner_name,
        vendor_name=vendor_name,
        start_date=date.fromisoformat(start_date) if start_date else None,
        end_date=date.fromisoformat(end_date),
        warning_days=warning_days,
        contract_number=contract_number,
        comment=comment,
    )
    crud.create_license(db, payload)
    return RedirectResponse(url="/", status_code=303)


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}
