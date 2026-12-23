"""Adaptive Aptitude Engine with server-side timer enforcement."""

import time
import uuid
from dataclasses import dataclass, field
from sqlalchemy.orm import Session

from backend.app.models.assessment import MCQQuestion


@dataclass
class AptitudeSession:
    session_id: str
    user_id: int
    total_questions: int
    time_limit_seconds: int
    started_at: float
    current_difficulty: int = 2
    asked_ids: list[int] = field(default_factory=list)
    answers: list[dict] = field(default_factory=list)
    active_question_id: int | None = None
    finished: bool = False


# In-memory store for active timed sessions (persisted to quiz_results on finish)
_SESSIONS: dict[str, AptitudeSession] = {}


def pick_next_question(db: Session, sess: AptitudeSession) -> MCQQuestion | None:
    pool = (
        db.query(MCQQuestion)
        .filter(MCQQuestion.source_type == "aptitude")
        .all()
    )
    unseen = [q for q in pool if q.id not in sess.asked_ids]
    if not unseen:
        return None
    # Prefer exact difficulty match, else nearest difficulty
    unseen.sort(key=lambda q: (abs(q.difficulty - sess.current_difficulty), q.id))
    chosen = unseen[0]
    sess.asked_ids.append(chosen.id)
    sess.active_question_id = chosen.id
    return chosen


def start_session(
    db: Session,
    user_id: int,
    total_questions: int = 6,
    time_limit_seconds: int = 300,
) -> tuple[AptitudeSession, MCQQuestion | None]:
    sess = AptitudeSession(
        session_id=uuid.uuid4().hex,
        user_id=user_id,
        total_questions=max(1, min(20, total_questions)),
        time_limit_seconds=max(30, min(3600, time_limit_seconds)),
        started_at=time.time(),
        current_difficulty=2,
    )
    _SESSIONS[sess.session_id] = sess
    first_q = pick_next_question(db, sess)
    return sess, first_q


def get_session(session_id: str, user_id: int) -> AptitudeSession | None:
    sess = _SESSIONS.get(session_id)
    if not sess or sess.user_id != user_id:
        return None
    return sess


def remaining_seconds(sess: AptitudeSession) -> int:
    elapsed = int(time.time() - sess.started_at)
    return max(0, sess.time_limit_seconds - elapsed)


def compute_summary(sess: AptitudeSession) -> dict:
    elapsed = min(sess.time_limit_seconds + 5, int(time.time() - sess.started_at))
    timed_out = int(time.time() - sess.started_at) >= sess.time_limit_seconds
    total = len(sess.answers)
    correct = sum(1 for a in sess.answers if a["is_correct"])
    max_weight = sum(a["difficulty"] for a in sess.answers) or 1
    earned_weight = sum(a["difficulty"] for a in sess.answers if a["is_correct"])
    weighted_score = round((earned_weight / max_weight) * 100.0, 2) if total else 0.0
    avg_diff = round(sum(a["difficulty"] for a in sess.answers) / total, 2) if total else 2.0
    return {
        "total_questions": total,
        "correct_answers": correct,
        "score_percent": weighted_score,
        "avg_difficulty": avg_diff,
        "time_taken_seconds": elapsed,
        "timed_out": timed_out,
        "details": sess.answers,
    }


def close_session(session_id: str) -> None:
    _SESSIONS.pop(session_id, None)
