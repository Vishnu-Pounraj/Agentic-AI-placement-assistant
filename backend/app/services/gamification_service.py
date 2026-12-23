"""Gamification engine: XP awards, level progression, daily missions, streaks, badges, leaderboard."""

import json
import math
from datetime import date, datetime, timedelta
from functools import lru_cache
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.assessment import InterviewResult, QuizResult
from backend.app.models.gamification import Achievement, DailyTask, XPHistory
from backend.app.models.job import Application
from backend.app.models.resume import Resume
from backend.app.models.user import StudentProfile, User


def calculate_level(xp_total: int) -> int:
    return int(math.floor(math.sqrt(max(0, xp_total) / 100))) + 1


def level_bounds(level: int) -> tuple[int, int]:
    return ((level - 1) ** 2) * 100, (level ** 2) * 100


@lru_cache(maxsize=1)
def load_badges_catalog() -> list[dict]:
    path = settings.data_dir / "badges_catalog.json"
    return json.loads(path.read_text(encoding="utf-8"))


def ensure_daily_tasks(db: Session, user_id: int, target_date: date | None = None) -> list[DailyTask]:
    today = target_date or date.today()
    existing = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == user_id, DailyTask.task_date == today)
        .order_by(DailyTask.id.asc())
        .all()
    )
    if existing:
        return existing

    defaults = [
        ("Complete 1 Resume-Based MCQ Quiz", "mcq", 1, 30),
        ("Solve 1 Adaptive Aptitude Test", "aptitude", 1, 35),
        ("Complete 1 Mock Interview or Company Prep", "interview", 1, 40),
    ]
    tasks = [
        DailyTask(
            user_id=user_id,
            task_date=today,
            title=title,
            task_type=task_type,
            target_count=target_count,
            xp_reward=xp_reward,
        )
        for title, task_type, target_count, xp_reward in defaults
    ]
    db.add_all(tasks)
    db.flush()
    return tasks


def update_streak_on_activity(db: Session, profile: StudentProfile, today: date | None = None) -> int:
    current_day = today or date.today()
    if profile.last_active_date == current_day:
        return 0

    if profile.last_active_date == current_day - timedelta(days=1):
        profile.current_streak += 1
    else:
        profile.current_streak = 1

    if profile.current_streak > profile.longest_streak:
        profile.longest_streak = profile.current_streak

    profile.last_active_date = current_day
    bonus_xp = 10 * min(profile.current_streak, 7)
    profile.xp_total += bonus_xp
    profile.current_level = calculate_level(profile.xp_total)
    db.add(
        XPHistory(
            user_id=profile.user_id,
            activity_type="streak_bonus",
            xp_amount=bonus_xp,
            description=f"Daily streak bonus (Day {profile.current_streak})",
        )
    )
    return bonus_xp


def award_xp(
    db: Session,
    user_id: int,
    activity_type: str,
    xp_amount: int,
    description: str,
    reference_id: int | None = None,
    task_type: str | None = None,
) -> dict:
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    if not profile:
        profile = StudentProfile(user_id=user_id)
        db.add(profile)
        db.flush()

    update_streak_on_activity(db, profile)

    if xp_amount > 0:
        profile.xp_total += xp_amount
        profile.current_level = calculate_level(profile.xp_total)
        db.add(
            XPHistory(
                user_id=user_id,
                activity_type=activity_type,
                xp_amount=xp_amount,
                reference_id=reference_id,
                description=description,
            )
        )

    completed_mission_xp = 0
    if task_type:
        tasks = ensure_daily_tasks(db, user_id)
        for task in tasks:
            if task.task_type == task_type and not task.is_completed:
                task.completed_count = min(task.target_count, task.completed_count + 1)
                if task.completed_count >= task.target_count:
                    task.is_completed = True
                    task.completed_at = datetime.utcnow()
                    completed_mission_xp += task.xp_reward
                    profile.xp_total += task.xp_reward
                    profile.current_level = calculate_level(profile.xp_total)
                    db.add(
                        XPHistory(
                            user_id=user_id,
                            activity_type="daily_mission",
                            xp_amount=task.xp_reward,
                            reference_id=task.id,
                            description=f"Mission complete: {task.title}",
                        )
                    )

    db.flush()
    new_badges = check_and_unlock_badges(db, user_id)
    return {
        "xp_awarded": xp_amount + completed_mission_xp,
        "xp_total": profile.xp_total,
        "current_level": profile.current_level,
        "current_streak": profile.current_streak,
        "new_badges": new_badges,
    }


def check_and_unlock_badges(db: Session, user_id: int) -> list[dict]:
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    if not profile:
        return []

    existing_codes = {
        row[0] for row in db.query(Achievement.badge_code).filter(Achievement.user_id == user_id).all()
    }

    resume_count = db.query(Resume).filter(Resume.user_id == user_id).count()
    max_ats = float(db.query(func.max(Resume.ats_score)).filter(Resume.user_id == user_id).scalar() or 0)
    mcq_count = db.query(QuizResult).filter(QuizResult.user_id == user_id, QuizResult.quiz_type == "resume_mcq").count()
    max_apt = float(
        db.query(func.max(QuizResult.score_percent))
        .filter(QuizResult.user_id == user_id, QuizResult.quiz_type == "aptitude")
        .scalar()
        or 0
    )
    interview_count = db.query(InterviewResult).filter(InterviewResult.user_id == user_id).count()
    used_tamil = (
        profile.preferred_language in ("ta", "bilingual")
        or db.query(InterviewResult)
        .filter(InterviewResult.user_id == user_id, InterviewResult.language.in_(["ta", "bilingual"]))
        .count()
        > 0
        or db.query(XPHistory)
        .filter(XPHistory.user_id == user_id, XPHistory.activity_type == "tamil_chat")
        .count()
        > 0
    )
    app_count = db.query(Application).filter(Application.user_id == user_id).count()

    metrics = {
        "resume_count": resume_count,
        "max_ats_score": max_ats,
        "mcq_quiz_count": mcq_count,
        "max_aptitude_score": max_apt,
        "streak_days": max(profile.current_streak, profile.longest_streak),
        "interview_count": interview_count,
        "used_tamil_mode": used_tamil,
        "application_count": app_count,
        "xp_total": profile.xp_total,
    }

    unlocked_now: list[dict] = []
    for badge in load_badges_catalog():
        code = badge["badge_code"]
        if code in existing_codes:
            continue
        rule = badge.get("rule", {})
        val = metrics.get(rule.get("type"))
        ok = False
        if "gte" in rule and val is not None:
            ok = val >= rule["gte"]
        elif "equals" in rule:
            ok = val == rule["equals"]
        if ok:
            ach = Achievement(
                user_id=user_id,
                badge_code=code,
                badge_name=badge["badge_name"],
                badge_description=badge["badge_description"],
                badge_icon=badge.get("badge_icon", "🏆"),
            )
            db.add(ach)
            unlocked_now.append(badge)
    db.flush()
    return unlocked_now


def get_leaderboard(db: Session, limit: int = 25) -> list[dict]:
    rows = (
        db.query(User, StudentProfile)
        .join(StudentProfile, StudentProfile.user_id == User.id)
        .filter(User.is_active.is_(True))
        .order_by(StudentProfile.xp_total.desc(), StudentProfile.current_streak.desc(), User.id.asc())
        .limit(limit)
        .all()
    )
    badge_counts = dict(
        db.query(Achievement.user_id, func.count(Achievement.id)).group_by(Achievement.user_id).all()
    )
    result = []
    for rank, (user, profile) in enumerate(rows, start=1):
        result.append(
            {
                "rank": rank,
                "user_id": user.id,
                "full_name": user.full_name,
                "target_role": profile.target_role or "Placement Candidate",
                "xp_total": profile.xp_total,
                "current_level": profile.current_level,
                "current_streak": profile.current_streak,
                "badges_count": int(badge_counts.get(user.id, 0)),
            }
        )
    return result
