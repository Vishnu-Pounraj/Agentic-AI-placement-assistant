"""Job Application Tracker CRUD endpoints."""

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.job import Application
from backend.app.models.user import User
from backend.app.services.gamification_service import check_and_unlock_badges

router = APIRouter(prefix="/api/tracker", tags=["Job Application Tracker"])

VALID_STATUS = "^(saved|applied|assessment|interview|offer|rejected)$"


class ApplicationCreate(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=150)
    role_title: str = Field(..., min_length=1, max_length=150)
    status: str = Field(default="saved", pattern=VALID_STATUS)
    applied_date: date | None = None
    follow_up_date: date | None = None
    job_url: str | None = Field(default=None, max_length=500)
    package_lpa: float | None = Field(default=None, ge=0)
    notes: str | None = None


class ApplicationUpdate(BaseModel):
    company_name: str | None = Field(default=None, max_length=150)
    role_title: str | None = Field(default=None, max_length=150)
    status: str | None = Field(default=None, pattern=VALID_STATUS)
    applied_date: date | None = None
    follow_up_date: date | None = None
    job_url: str | None = Field(default=None, max_length=500)
    package_lpa: float | None = Field(default=None, ge=0)
    notes: str | None = None


def _serialize(a: Application) -> dict:
    return {
        "id": a.id,
        "company_name": a.company_name,
        "role_title": a.role_title,
        "status": a.status,
        "applied_date": a.applied_date.isoformat() if a.applied_date else None,
        "follow_up_date": a.follow_up_date.isoformat() if a.follow_up_date else None,
        "job_url": a.job_url,
        "package_lpa": float(a.package_lpa) if a.package_lpa is not None else None,
        "notes": a.notes,
        "updated_at": a.updated_at.isoformat() if a.updated_at else None,
    }


@router.get("")
def list_applications(
    status_filter: str | None = Query(default=None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Application).filter(Application.user_id == current_user.id)
    if status_filter:
        q = q.filter(Application.status == status_filter)
    rows = q.order_by(Application.updated_at.desc()).all()
    return {"applications": [_serialize(r) for r in rows]}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app_row = Application(
        user_id=current_user.id,
        company_name=payload.company_name.strip(),
        role_title=payload.role_title.strip(),
        status=payload.status,
        applied_date=payload.applied_date,
        follow_up_date=payload.follow_up_date,
        job_url=payload.job_url,
        package_lpa=Decimal(str(payload.package_lpa)) if payload.package_lpa is not None else None,
        notes=payload.notes,
    )
    db.add(app_row)
    db.flush()
    new_badges = check_and_unlock_badges(db, current_user.id)
    db.commit()
    db.refresh(app_row)
    return {"application": _serialize(app_row), "new_badges": new_badges}


@router.patch("/{app_id}")
def update_application(
    app_id: int,
    payload: ApplicationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(Application)
        .filter(Application.id == app_id, Application.user_id == current_user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Application not found.")
    for field, val in payload.model_dump(exclude_unset=True).items():
        if field == "package_lpa" and val is not None:
            val = Decimal(str(val))
        setattr(row, field, val)
    db.commit()
    db.refresh(row)
    return {"application": _serialize(row)}


@router.delete("/{app_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(Application)
        .filter(Application.id == app_id, Application.user_id == current_user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Application not found.")
    db.delete(row)
    db.commit()
    return None
