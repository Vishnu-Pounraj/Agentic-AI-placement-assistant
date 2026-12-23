"""Job Descriptions CRUD and hybrid Resume-to-JD matching + Career Agent advice."""

from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.app.agents.graph import run_agent_graph
from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.job import JobDescription, JobMatch
from backend.app.models.resume import Resume
from backend.app.models.user import User
from backend.app.services.gamification_service import award_xp
from backend.app.services.matching_service import compute_job_match
from backend.app.services.skill_extractor import extract_skills

router = APIRouter(prefix="/api/jobs", tags=["Job Matching"])


class JobCreateRequest(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=150)
    role_title: str = Field(..., min_length=2, max_length=150)
    location: str | None = Field(default=None, max_length=120)
    experience_level: str = Field(default="Fresher / Entry", max_length=60)
    description_text: str = Field(..., min_length=20)
    required_skills: list[str] | None = None


class JobMatchRequest(BaseModel):
    resume_id: int | None = None
    job_description_id: int | None = None
    custom_jd_text: str | None = None
    company_name: str | None = "Target Company"
    role_title: str | None = "Target Role"
    language: str = Field(default="en", pattern="^(en|ta|bilingual)$")
    include_ai_advice: bool = True


@router.get("")
def list_jobs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(JobDescription)
        .filter(or_(JobDescription.user_id.is_(None), JobDescription.user_id == current_user.id))
        .order_by(JobDescription.created_at.desc())
        .all()
    )
    return {
        "jobs": [
            {
                "id": j.id,
                "company_name": j.company_name,
                "role_title": j.role_title,
                "location": j.location,
                "experience_level": j.experience_level,
                "description_text": j.description_text,
                "required_skills": j.required_skills_json or [],
                "is_seeded": j.user_id is None,
            }
            for j in rows
        ]
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    skills = payload.required_skills or [s["skill_name"] for s in extract_skills(payload.description_text)]
    jd = JobDescription(
        user_id=current_user.id,
        company_name=payload.company_name.strip(),
        role_title=payload.role_title.strip(),
        location=payload.location,
        experience_level=payload.experience_level,
        description_text=payload.description_text.strip(),
        required_skills_json=skills,
    )
    db.add(jd)
    db.commit()
    db.refresh(jd)
    return {"id": jd.id, "company_name": jd.company_name, "role_title": jd.role_title, "required_skills": skills}


@router.post("/match")
def match_resume_to_job(
    payload: JobMatchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == payload.resume_id, Resume.user_id == current_user.id)
        .first()
        if payload.resume_id
        else db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.is_active.desc(), Resume.uploaded_at.desc())
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Upload a resume first in Resume Lab.")

    if payload.job_description_id:
        jd = db.query(JobDescription).filter(JobDescription.id == payload.job_description_id).first()
        if not jd:
            raise HTTPException(status_code=404, detail="Job description not found.")
    elif payload.custom_jd_text and len(payload.custom_jd_text.strip()) >= 20:
        req_skills = [s["skill_name"] for s in extract_skills(payload.custom_jd_text)]
        jd = JobDescription(
            user_id=current_user.id,
            company_name=(payload.company_name or "Custom Company").strip(),
            role_title=(payload.role_title or "Custom Role").strip(),
            description_text=payload.custom_jd_text.strip(),
            required_skills_json=req_skills,
        )
        db.add(jd)
        db.flush()
    else:
        raise HTTPException(status_code=400, detail="Select a saved JD or paste custom JD text (min 20 chars).")

    res_skills = [s.skill_name for s in resume.skills]
    metrics = compute_job_match(
        resume_text=resume.extracted_text or "",
        resume_skills=res_skills,
        jd_text=jd.description_text,
        jd_required_skills=jd.required_skills_json,
    )

    advice = ""
    if payload.include_ai_advice:
        try:
            agent_res = run_agent_graph(
                {
                    "user_id": current_user.id,
                    "intent": "career",
                    "language": payload.language,
                    "resume_skills": res_skills,
                    "missing_skills": metrics["missing_skills"],
                    "job_description": jd.description_text,
                    "match_score": metrics["match_score"],
                }
            )
            advice = agent_res.get("response_text", "")
        except HTTPException as exc:
            advice = f"(AI Career advice unavailable: {exc.detail})"

    match_row = JobMatch(
        user_id=current_user.id,
        resume_id=resume.id,
        job_description_id=jd.id,
        match_score=Decimal(str(metrics["match_score"])),
        tfidf_score=Decimal(str(metrics["tfidf_score"])),
        semantic_score=Decimal(str(metrics["semantic_score"])),
        skill_overlap_score=Decimal(str(metrics["skill_overlap_score"])),
        matched_skills_json=metrics["matched_skills"],
        missing_skills_json=metrics["missing_skills"],
        career_recommendations=advice,
    )
    db.add(match_row)
    db.flush()

    xp_result = award_xp(
        db,
        current_user.id,
        activity_type="job_match",
        xp_amount=20,
        description=f"Matched resume against {jd.company_name} – {jd.role_title}",
        reference_id=match_row.id,
    )
    db.commit()

    return {
        "match_id": match_row.id,
        "company_name": jd.company_name,
        "role_title": jd.role_title,
        "resume_filename": resume.original_filename,
        **metrics,
        "career_recommendations": advice,
        "gamification": xp_result,
    }


@router.get("/matches")
def match_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(JobMatch, JobDescription)
        .join(JobDescription, JobDescription.id == JobMatch.job_description_id)
        .filter(JobMatch.user_id == current_user.id)
        .order_by(JobMatch.created_at.desc())
        .limit(20)
        .all()
    )
    return {
        "matches": [
            {
                "id": m.id,
                "company_name": jd.company_name,
                "role_title": jd.role_title,
                "match_score": float(m.match_score),
                "matched_skills": m.matched_skills_json or [],
                "missing_skills": m.missing_skills_json or [],
                "career_recommendations": m.career_recommendations or "",
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m, jd in rows
        ]
    }
