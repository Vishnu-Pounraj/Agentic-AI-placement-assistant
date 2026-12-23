from datetime import date, timedelta

from backend.app.models.user import StudentProfile, User
from backend.app.services.gamification_service import (
    award_xp,
    calculate_level,
    check_and_unlock_badges,
    get_leaderboard,
    update_streak_on_activity,
)


def test_xp_streak_badges_and_leaderboard(test_db_session):
    u1 = User(full_name="Alice", email="alice@test.local", password_hash="x")
    u2 = User(full_name="Bob", email="bob@test.local", password_hash="x")
    test_db_session.add_all([u1, u2])
    test_db_session.flush()
    p1 = StudentProfile(user_id=u1.id, preferred_language="en")
    p2 = StudentProfile(user_id=u2.id, preferred_language="ta")
    test_db_session.add_all([p1, p2])
    test_db_session.commit()

    # Consecutive streak increment
    day1 = date.today() - timedelta(days=1)
    assert update_streak_on_activity(test_db_session, p1, today=day1) == 10
    assert update_streak_on_activity(test_db_session, p1, today=date.today()) == 20
    # Same day again awards 0
    assert update_streak_on_activity(test_db_session, p1, today=date.today()) == 0

    res = award_xp(test_db_session, u1.id, "mcq_complete", 1000, "Big quiz bonus", task_type="mcq")
    test_db_session.commit()
    assert res["xp_total"] >= 1030
    assert res["current_level"] == calculate_level(res["xp_total"])

    # Badge idempotency (calling twice should not duplicate)
    b_codes_first = {b["badge_code"] for b in res["new_badges"]}
    assert "xp_1000" in b_codes_first
    assert check_and_unlock_badges(test_db_session, u1.id) == []

    board = get_leaderboard(test_db_session)
    assert board[0]["full_name"] == "Alice"
    assert board[0]["rank"] == 1
