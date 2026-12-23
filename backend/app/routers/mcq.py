"""Resume-based MCQ Agent generation, grading, and quiz history."""

from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.agents.graph import run_agent_graph
from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.assessment import MCQQuestion, QuizResult
from backend.app.models.resume import Resume
from backend.app.models.user import User
from backend.app.services.gamification_service import award_xp

router = APIRouter(prefix="/api/mcq", tags=["MCQ Engine"])


class McqGenerateRequest(BaseModel):
    resume_id: int | None = None
    topic: str | None = None
    difficulty: str = Field(default="medium", pattern="^(easy|medium|hard)$")
    count: int = Field(default=5, ge=1, le=10)


class McqAnswerItem(BaseModel):
    question_id: int
    selected_option: str = Field(..., pattern="^[ABCDabcd]$")


class McqSubmitRequest(BaseModel):
    topic: str | None = "Resume Quiz"
    time_taken_seconds: int = Field(default=0, ge=0)
    answers: list[McqAnswerItem] = Field(..., min_length=1)


@router.post("/generate")
def generate_mcqs(
    payload: McqGenerateRequest,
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
    skills = [s.skill_name for s in resume.skills] if resume else []
    res_text = resume.extracted_text if resume else ""

    agent_res = run_agent_graph(
        {
            "user_id": current_user.id,
            "intent": "mcq",
            "resume_id": resume.id if resume else None,
            "resume_text": res_text or "",
            "resume_skills": skills,
            "topic": payload.topic or "",
            "difficulty": payload.difficulty,
            "count": payload.count,
        }
    )
    items = agent_res.get("structured_output") or []
    if not items:
        raise HTTPException(status_code=502, detail="MCQ Agent did not return valid questions. Try again.")

    saved = []
    for item in items:
        row = MCQQuestion(
            user_id=current_user.id,
            resume_id=resume.id if resume else None,
            source_type="resume_mcq",
            topic=item["topic"],
            difficulty=item["difficulty"],
            question_text=item["question_text"],
            options_json=item["options"],
            correct_option=item["correct_option"],
            explanation=item["explanation"],
        )
        db.add(row)
        saved.append(row)
    db.commit()
    for r in saved:
        db.refresh(r)

    return {
        "questions": [
            {
                "id": q.id,
                "topic": q.topic,
                "difficulty": q.difficulty,
                "question_text": q.question_text,
                "options": q.options_json,
            }
            for q in saved
        ]
    }


@router.post("/submit")
def submit_mcqs(
    payload: McqSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q_ids = [a.question_id for a in payload.answers]
    rows = {q.id: q for q in db.query(MCQQuestion).filter(MCQQuestion.id.in_(q_ids)).all()}
    if not rows:
        raise HTTPException(status_code=404, detail="Submitted questions not found.")

    details = []
    correct_count = 0
    for ans in payload.answers:
        q = rows.get(ans.question_id)
        if not q:
            continue
        selected = ans.selected_option.upper()
        is_ok = selected == q.correct_option.upper()
        if is_ok:
            correct_count += 1
        details.append(
            {
                "question_id": q.id,
                "question_text": q.question_text,
                "selected_option": selected,
                "correct_option": q.correct_option.upper(),
                "is_correct": is_ok,
                "explanation": q.explanation or "",
            }
        )

    total = len(details)
    score_pct = round((correct_count / total) * 100.0, 2) if total else 0.0
    xp = correct_count * 10 + (20 if score_pct >= 80 else 0)

    qr = QuizResult(
        user_id=current_user.id,
        quiz_type="resume_mcq",
        topic=payload.topic or "Resume Quiz",
        total_questions=total,
        correct_answers=correct_count,
        score_percent=Decimal(str(score_pct)),
        time_taken_seconds=payload.time_taken_seconds,
        details_json=details,
        xp_awarded=xp,
    )
    db.add(qr)
    db.flush()

    gamification = award_xp(
        db,
        current_user.id,
        activity_type="mcq_complete",
        xp_amount=xp,
        description=f"Completed MCQ quiz ({correct_count}/{total})",
        reference_id=qr.id,
        task_type="mcq",
    )
    db.commit()

    return {
        "result_id": qr.id,
        "total_questions": total,
        "correct_answers": correct_count,
        "score_percent": score_pct,
        "details": details,
        "gamification": gamification,
    }


@router.get("/history")
def mcq_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(QuizResult)
        .filter(QuizResult.user_id == current_user.id)
        .order_by(QuizResult.taken_at.desc())
        .limit(20)
        .all()
    )
    return {
        "history": [
            {
                "id": r.id,
                "quiz_type": r.quiz_type,
                "topic": r.topic,
                "total_questions": r.total_questions,
                "correct_answers": r.correct_answers,
                "score_percent": float(r.score_percent),
                "avg_difficulty": float(r.avg_difficulty or 2),
                "time_taken_seconds": r.time_taken_seconds,
                "xp_awarded": r.xp_awarded,
                "taken_at": r.taken_at.isoformat() if r.taken_at else None,
            }
            for r in rows
        ]
    }
