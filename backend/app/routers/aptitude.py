"""Adaptive Timed Aptitude Test endpoints with server-side timer validation."""

from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.assessment import MCQQuestion, QuizResult
from backend.app.models.user import User
from backend.app.services import aptitude_engine
from backend.app.services.gamification_service import award_xp

router = APIRouter(prefix="/api/aptitude", tags=["Adaptive Aptitude"])


class AptitudeStartRequest(BaseModel):
    total_questions: int = Field(default=6, ge=3, le=15)
    time_limit_seconds: int = Field(default=300, ge=60, le=1800)


class AptitudeAnswerRequest(BaseModel):
    session_id: str
    question_id: int
    selected_option: str = Field(..., pattern="^[ABCDabcd]$")


class AptitudeFinishRequest(BaseModel):
    session_id: str


def _pub_question(q: MCQQuestion | None) -> dict | None:
    if not q:
        return None
    return {
        "id": q.id,
        "topic": q.topic,
        "difficulty": q.difficulty,
        "question_text": q.question_text,
        "options": q.options_json,
    }


def _finalize_session(db: Session, user_id: int, sess: aptitude_engine.AptitudeSession) -> dict:
    if sess.finished:
        raise HTTPException(status_code=400, detail="Session already finalized.")
    sess.finished = True
    summary = aptitude_engine.compute_summary(sess)
    weighted_correct_xp = sum(a["difficulty"] * 5 for a in summary["details"] if a["is_correct"])
    xp = 30 + weighted_correct_xp

    qr = QuizResult(
        user_id=user_id,
        quiz_type="aptitude",
        topic="Adaptive Aptitude",
        total_questions=summary["total_questions"],
        correct_answers=summary["correct_answers"],
        score_percent=Decimal(str(summary["score_percent"])),
        avg_difficulty=Decimal(str(summary["avg_difficulty"])),
        time_taken_seconds=summary["time_taken_seconds"],
        details_json=summary["details"],
        xp_awarded=xp,
    )
    db.add(qr)
    db.flush()

    gamification = award_xp(
        db,
        user_id,
        activity_type="aptitude_complete",
        xp_amount=xp,
        description=f"Completed adaptive aptitude ({summary['correct_answers']}/{summary['total_questions']})",
        reference_id=qr.id,
        task_type="aptitude",
    )
    db.commit()
    aptitude_engine.close_session(sess.session_id)
    return {
        "done": True,
        "result_id": qr.id,
        **summary,
        "gamification": gamification,
    }


@router.post("/start")
def start_aptitude(
    payload: AptitudeStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess, first_q = aptitude_engine.start_session(
        db,
        current_user.id,
        total_questions=payload.total_questions,
        time_limit_seconds=payload.time_limit_seconds,
    )
    if not first_q:
        aptitude_engine.close_session(sess.session_id)
        raise HTTPException(status_code=404, detail="Aptitude bank is empty. Run `python scripts/seed_data.py`.")
    return {
        "session_id": sess.session_id,
        "total_questions": sess.total_questions,
        "question_number": 1,
        "current_difficulty": sess.current_difficulty,
        "remaining_seconds": aptitude_engine.remaining_seconds(sess),
        "question": _pub_question(first_q),
    }


@router.post("/answer")
def answer_aptitude(
    payload: AptitudeAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess = aptitude_engine.get_session(payload.session_id, current_user.id)
    if not sess:
        raise HTTPException(status_code=404, detail="Aptitude session not found or expired.")

    rem = aptitude_engine.remaining_seconds(sess)
    if rem <= 0:
        return _finalize_session(db, current_user.id, sess)

    q = db.query(MCQQuestion).filter(MCQQuestion.id == payload.question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found.")

    selected = payload.selected_option.upper()
    is_correct = selected == q.correct_option.upper()
    sess.answers.append(
        {
            "question_id": q.id,
            "topic": q.topic,
            "difficulty": q.difficulty,
            "selected_option": selected,
            "correct_option": q.correct_option.upper(),
            "is_correct": is_correct,
            "explanation": q.explanation or "",
        }
    )

    # Adaptive difficulty step-up / step-down
    if is_correct:
        sess.current_difficulty = min(5, sess.current_difficulty + 1)
    else:
        sess.current_difficulty = max(1, sess.current_difficulty - 1)

    feedback = {
        "is_correct": is_correct,
        "correct_option": q.correct_option.upper(),
        "explanation": q.explanation or "",
    }

    if len(sess.answers) >= sess.total_questions:
        final = _finalize_session(db, current_user.id, sess)
        final["last_feedback"] = feedback
        return final

    next_q = aptitude_engine.pick_next_question(db, sess)
    if not next_q:
        final = _finalize_session(db, current_user.id, sess)
        final["last_feedback"] = feedback
        return final

    return {
        "done": False,
        "session_id": sess.session_id,
        "question_number": len(sess.answers) + 1,
        "total_questions": sess.total_questions,
        "current_difficulty": sess.current_difficulty,
        "remaining_seconds": aptitude_engine.remaining_seconds(sess),
        "last_feedback": feedback,
        "question": _pub_question(next_q),
    }


@router.post("/finish")
def finish_aptitude(
    payload: AptitudeFinishRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess = aptitude_engine.get_session(payload.session_id, current_user.id)
    if not sess:
        raise HTTPException(status_code=404, detail="Aptitude session not found or already closed.")
    return _finalize_session(db, current_user.id, sess)
