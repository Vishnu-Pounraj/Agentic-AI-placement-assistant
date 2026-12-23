"""Personalized Learning Roadmap Agent & Study Progress CRUD."""

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.agents.graph import run_agent_graph
from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.gamification import StudyProgress
from backend.app.models.job import JobMatch
from backend.app.models.resume import Resume
from backend.app.models.user import User
from backend.app.services.gamification_service import award_xp

router = APIRouter(prefix="/api/roadmap", tags=["Roadmap Agent"])


class RoadmapGenerateRequest(BaseModel):
    target_role: str | None = None
    weeks: int = Field(default=4, ge=1, le=12)
    missing_skills: list[str] | None = None


class RoadmapUpdateRequest(BaseModel):
    status: str = Field(..., pattern="^(pending|in_progress|completed)$")
    progress_percent: int | None = Field(default=None, ge=0, le=100)


def _serialize_module(m: StudyProgress) -> dict:
    return {
        "id": m.id,
        "roadmap_name": m.roadmap_name,
        "week_number": m.week_number,
        "module_title": m.module_title,
        "topic_focus": m.topic_focus,
        "resources": m.resources_json or [],
        "status": m.status,
        "progress_percent": m.progress_percent,
    }


@router.get("")
def get_roadmap(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(StudyProgress)
        .filter(StudyProgress.user_id == current_user.id)
        .order_by(StudyProgress.week_number.asc(), StudyProgress.id.asc())
        .all()
    )
    return {"modules": [_serialize_module(r) for r in rows]}


@router.post("/generate")
def generate_roadmap(
    payload: RoadmapGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    role = (
        payload.target_role
        or (current_user.profile.target_role if current_user.profile else None)
        or "Software Engineer"
    )
    latest_resume = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.is_active.desc(), Resume.uploaded_at.desc())
        .first()
    )
    skills = [s.skill_name for s in latest_resume.skills] if latest_resume else []
    missing = payload.missing_skills or []
    if not missing:
        latest_match = (
            db.query(JobMatch)
            .filter(JobMatch.user_id == current_user.id)
            .order_by(JobMatch.created_at.desc())
            .first()
        )
        if latest_match and latest_match.missing_skills_json:
            missing = latest_match.missing_skills_json

    result = run_agent_graph(
        {
            "user_id": current_user.id,
            "intent": "roadmap",
            "role_title": role,
            "resume_skills": skills,
            "missing_skills": missing,
            "weeks": payload.weeks,
        }
    )
    plan = result.get("structured_output") or {}
    roadmap_name = str(plan.get("roadmap_name") or f"{payload.weeks}-Week {role} Plan")[:160]
    modules_data = plan.get("modules") or []

    # Replace previous plan cleanly
    db.query(StudyProgress).filter(StudyProgress.user_id == current_user.id).delete()
    saved = []
    for mod in modules_data:
        row = StudyProgress(
            user_id=current_user.id,
            roadmap_name=roadmap_name,
            week_number=int(mod.get("week_number") or 1),
            module_title=str(mod.get("module_title") or "Study Module")[:200],
            topic_focus=str(mod.get("topic_focus") or "")[:150],
            resources_json=mod.get("resources") or [],
            status="pending",
            progress_percent=0,
        )
        db.add(row)
        saved.append(row)
    db.commit()
    for r in saved:
        db.refresh(r)

    return {
        "roadmap_name": roadmap_name,
        "modules": [_serialize_module(r) for r in saved],
    }


@router.patch("/{module_id}")
def update_module(
    module_id: int,
    payload: RoadmapUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(StudyProgress)
        .filter(StudyProgress.id == module_id, StudyProgress.user_id == current_user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Roadmap module not found.")

    was_completed = row.status == "completed"
    row.status = payload.status
    if payload.progress_percent is not None:
        row.progress_percent = payload.progress_percent
    elif payload.status == "completed":
        row.progress_percent = 100
    elif payload.status == "in_progress" and row.progress_percent == 0:
        row.progress_percent = 50
    elif payload.status == "pending":
        row.progress_percent = 0

    gamification = None
    if payload.status == "completed" and not was_completed:
        row.completed_at = datetime.utcnow()
        gamification = award_xp(
            db,
            current_user.id,
            activity_type="roadmap_complete",
            xp_amount=35,
            description=f"Completed roadmap module: {row.module_title}",
            reference_id=row.id,
            task_type="roadmap",
        )

    db.commit()
    db.refresh(row)
    return {"module": _serialize_module(row), "gamification": gamification}
