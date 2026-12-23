"""AI Mock Interview Agent endpoints (text & voice modes, EN/TA/bilingual)."""

from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.agents.graph import run_agent_graph
from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.assessment import InterviewResult
from backend.app.models.resume import Resume
from backend.app.models.user import User
from backend.app.services.gamification_service import award_xp

router = APIRouter(prefix="/api/interview", tags=["Mock Interview"])


class InterviewStartRequest(BaseModel):
    company_name: str = Field(default="General Tech", max_length=150)
    role_title: str = Field(default="Software Engineer", max_length=150)
    interview_mode: str = Field(default="text", pattern="^(text|voice)$")
    language: str = Field(default="en", pattern="^(en|ta|bilingual)$")


class InterviewTurnRequest(BaseModel):
    company_name: str = "General Tech"
    role_title: str = "Software Engineer"
    language: str = Field(default="en", pattern="^(en|ta|bilingual)$")
    history: list[dict[str, str]] = Field(default_factory=list)
    answer: str = Field(..., min_length=1, max_length=3000)


class InterviewCompleteRequest(BaseModel):
    company_name: str = "General Tech"
    role_title: str = "Software Engineer"
    interview_mode: str = Field(default="text", pattern="^(text|voice)$")
    language: str = Field(default="en", pattern="^(en|ta|bilingual)$")
    history: list[dict[str, str]] = Field(..., min_length=1)


def _latest_resume(db: Session, user_id: int) -> Resume | None:
    return (
        db.query(Resume)
        .filter(Resume.user_id == user_id)
        .order_by(Resume.is_active.desc(), Resume.uploaded_at.desc())
        .first()
    )


@router.post("/start")
def start_interview(
    payload: InterviewStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = _latest_resume(db, current_user.id)
    res = run_agent_graph(
        {
            "user_id": current_user.id,
            "intent": "interview",
            "action": "turn",
            "company_name": payload.company_name,
            "role_title": payload.role_title,
            "language": payload.language,
            "resume_text": resume.extracted_text if resume else "",
            "interview_history": [],
            "query": "Start the mock interview and ask your first question.",
        }
    )
    question = res.get("response_text", "")
    return {
        "question": question,
        "history": [{"role": "interviewer", "content": question}],
    }


@router.post("/turn")
def interview_turn(
    payload: InterviewTurnRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = _latest_resume(db, current_user.id)
    updated_history = list(payload.history) + [{"role": "candidate", "content": payload.answer}]
    res = run_agent_graph(
        {
            "user_id": current_user.id,
            "intent": "interview",
            "action": "turn",
            "company_name": payload.company_name,
            "role_title": payload.role_title,
            "language": payload.language,
            "resume_text": resume.extracted_text if resume else "",
            "interview_history": updated_history,
            "query": payload.answer,
        }
    )
    reply = res.get("response_text", "")
    updated_history.append({"role": "interviewer", "content": reply})
    return {"reply": reply, "history": updated_history}


@router.post("/complete")
def complete_interview(
    payload: InterviewCompleteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = _latest_resume(db, current_user.id)
    res = run_agent_graph(
        {
            "user_id": current_user.id,
            "intent": "interview",
            "action": "evaluate",
            "company_name": payload.company_name,
            "role_title": payload.role_title,
            "language": payload.language,
            "interview_history": payload.history,
        }
    )
    eval_data = res.get("structured_output") or {}
    overall = float(eval_data.get("overall_score", 60))
    comm = float(eval_data.get("communication_score", 60))
    tech = float(eval_data.get("technical_score", 60))
    conf = float(eval_data.get("confidence_score", 60))
    xp = 75 + (25 if overall >= 75 else 0)

    row = InterviewResult(
        user_id=current_user.id,
        resume_id=resume.id if resume else None,
        company_name=payload.company_name,
        role_title=payload.role_title,
        interview_mode=payload.interview_mode,
        language=payload.language,
        transcript_json=payload.history,
        overall_score=Decimal(str(round(overall, 2))),
        communication_score=Decimal(str(round(comm, 2))),
        technical_score=Decimal(str(round(tech, 2))),
        confidence_score=Decimal(str(round(conf, 2))),
        strengths_json=eval_data.get("strengths") or [],
        improvements_json=eval_data.get("improvements") or [],
        xp_awarded=xp,
    )
    db.add(row)
    db.flush()

    gamification = award_xp(
        db,
        current_user.id,
        activity_type="interview_complete",
        xp_amount=xp,
        description=f"Completed AI mock interview for {payload.company_name}",
        reference_id=row.id,
        task_type="interview",
    )
    db.commit()

    return {
        "result_id": row.id,
        "overall_score": overall,
        "communication_score": comm,
        "technical_score": tech,
        "confidence_score": conf,
        "strengths": eval_data.get("strengths") or [],
        "improvements": eval_data.get("improvements") or [],
        "summary": eval_data.get("summary") or "",
        "gamification": gamification,
    }


@router.get("/history")
def interview_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(InterviewResult)
        .filter(InterviewResult.user_id == current_user.id)
        .order_by(InterviewResult.conducted_at.desc())
        .limit(15)
        .all()
    )
    return {
        "history": [
            {
                "id": r.id,
                "company_name": r.company_name,
                "role_title": r.role_title,
                "interview_mode": r.interview_mode,
                "language": r.language,
                "overall_score": float(r.overall_score),
                "communication_score": float(r.communication_score),
                "technical_score": float(r.technical_score),
                "confidence_score": float(r.confidence_score),
                "xp_awarded": r.xp_awarded,
                "conducted_at": r.conducted_at.isoformat() if r.conducted_at else None,
            }
            for r in rows
        ]
    }
