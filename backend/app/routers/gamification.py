"""Gamification endpoints: summary, XP, levels, badges, daily missions, streaks, leaderboard."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.gamification import Achievement, XPHistory
from backend.app.models.user import StudentProfile, User
from backend.app.services.gamification_service import (
    check_and_unlock_badges,
    ensure_daily_tasks,
    get_leaderboard,
    level_bounds,
    load_badges_catalog,
)

router = APIRouter(prefix="/api/gamification", tags=["Gamification"])


@router.get("/summary")
def gamification_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = current_user.profile
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)
        db.flush()

    check_and_unlock_badges(db, current_user.id)
    db.commit()

    unlocked_rows = (
        db.query(Achievement)
        .filter(Achievement.user_id == current_user.id)
        .order_by(Achievement.unlocked_at.desc())
        .all()
    )
    unlocked_map = {a.badge_code: a for a in unlocked_rows}

    badges = []
    for b in load_badges_catalog():
        ach = unlocked_map.get(b["badge_code"])
        badges.append(
            {
                "badge_code": b["badge_code"],
                "badge_name": b["badge_name"],
                "badge_description": b["badge_description"],
                "badge_icon": b.get("badge_icon", "🏆"),
                "unlocked": ach is not None,
                "unlocked_at": ach.unlocked_at.isoformat() if ach and ach.unlocked_at else None,
            }
        )

    floor_xp, next_xp = level_bounds(profile.current_level)
    recent_xp = (
        db.query(XPHistory)
        .filter(XPHistory.user_id == current_user.id)
        .order_by(XPHistory.created_at.desc())
        .limit(15)
        .all()
    )

    return {
        "xp_total": profile.xp_total,
        "current_level": profile.current_level,
        "level_floor_xp": floor_xp,
        "next_level_xp": next_xp,
        "current_streak": profile.current_streak,
        "longest_streak": profile.longest_streak,
        "badges": badges,
        "recent_xp": [
            {
                "id": x.id,
                "activity_type": x.activity_type,
                "xp_amount": x.xp_amount,
                "description": x.description,
                "created_at": x.created_at.isoformat() if x.created_at else None,
            }
            for x in recent_xp
        ],
    }


@router.get("/daily-tasks")
def get_daily_tasks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tasks = ensure_daily_tasks(db, current_user.id)
    db.commit()
    return {
        "tasks": [
            {
                "id": t.id,
                "title": t.title,
                "task_type": t.task_type,
                "target_count": t.target_count,
                "completed_count": t.completed_count,
                "xp_reward": t.xp_reward,
                "is_completed": t.is_completed,
            }
            for t in tasks
        ]
    }


@router.get("/leaderboard")
def leaderboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = get_leaderboard(db, limit=30)
    return {"leaderboard": rows, "current_user_id": current_user.id}
