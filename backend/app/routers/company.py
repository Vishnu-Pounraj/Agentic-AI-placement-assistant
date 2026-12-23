"""Company Preparation Agent and seeded recruiter question bank endpoints."""

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.agents.graph import run_agent_graph
from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.assessment import CompanyQuestion
from backend.app.models.resume import Resume
from backend.app.models.user import User
from backend.app.services.gamification_service import award_xp

router = APIRouter(prefix="/api/company", tags=["Company Prep"])


class CompanyPrepareRequest(BaseModel):
    company_name: str = Field(..., min_length=2, max_length=120)
    role_title: str = Field(default="Software Engineer", max_length=120)


@router.get("/list")
def list_companies(db: Session = Depends(get_db)):
    rows = db.query(CompanyQuestion.company_name).distinct().order_by(CompanyQuestion.company_name).all()
    defaults = ["TCS", "Infosys", "Zoho", "Wipro", "Cognizant", "Amazon"]
    names = sorted(set(defaults) | {r[0] for r in rows})
    return {"companies": names}


@router.get("/{company_name}/questions")
def get_company_questions(
    company_name: str,
    round_type: str | None = Query(default=None),
    difficulty: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(CompanyQuestion).filter(CompanyQuestion.company_name.ilike(f"%{company_name}%"))
    if round_type:
        q = q.filter(CompanyQuestion.round_type == round_type)
    if difficulty:
        q = q.filter(CompanyQuestion.difficulty == difficulty)
    rows = q.order_by(CompanyQuestion.created_at.desc()).limit(30).all()
    return {
        "company_name": company_name,
        "questions": [
            {
                "id": r.id,
                "company_name": r.company_name,
                "role_title": r.role_title,
                "round_type": r.round_type,
                "difficulty": r.difficulty,
                "question_text": r.question_text,
                "ideal_answer": r.ideal_answer,
                "hints": r.hints_json or [],
                "source_tag": r.source_tag,
            }
            for r in rows
        ],
    }


@router.post("/prepare")
def prepare_company(
    payload: CompanyPrepareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    latest_resume = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.is_active.desc(), Resume.uploaded_at.desc())
        .first()
    )
    skills = [s.skill_name for s in latest_resume.skills] if latest_resume else []

    agent_res = run_agent_graph(
        {
            "user_id": current_user.id,
            "intent": "company",
            "company_name": payload.company_name.strip(),
            "role_title": payload.role_title.strip(),
            "resume_skills": skills,
        }
    )
    pack = agent_res.get("structured_output") or {}
    valid_rounds = {"aptitude", "coding", "technical", "hr", "system_design"}
    valid_diffs = {"easy", "medium", "hard"}

    saved = []
    for item in pack.get("questions") or []:
        if not item.get("question_text"):
            continue
        rt = str(item.get("round_type", "technical")).lower()
        df = str(item.get("difficulty", "medium")).lower()
        row = CompanyQuestion(
            company_name=payload.company_name.strip(),
            role_title=payload.role_title.strip(),
            round_type=rt if rt in valid_rounds else "technical",
            difficulty=df if df in valid_diffs else "medium",
            question_text=str(item["question_text"]),
            ideal_answer=str(item.get("ideal_answer") or ""),
            hints_json=item.get("hints") or [],
            source_tag="agent_generated",
        )
        db.add(row)
        saved.append(row)

    gamification = award_xp(
        db,
        current_user.id,
        activity_type="company_prep",
        xp_amount=25,
        description=f"Generated company prep pack for {payload.company_name}",
    )
    db.commit()
    return {
        "company_name": pack.get("company_name") or payload.company_name,
        "exam_pattern": pack.get("exam_pattern") or "",
        "focus_topics": pack.get("focus_topics") or [],
        "questions_added": len(saved),
        "questions": [
            {
                "id": q.id,
                "round_type": q.round_type,
                "difficulty": q.difficulty,
                "question_text": q.question_text,
                "ideal_answer": q.ideal_answer,
                "hints": q.hints_json or [],
            }
            for q in saved
        ],
        "gamification": gamification,
    }
