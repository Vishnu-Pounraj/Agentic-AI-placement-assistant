from backend.app.models.assessment import MCQQuestion
from backend.app.services import aptitude_engine


def _seed_apt(db):
    for d in range(1, 6):
        db.add(
            MCQQuestion(
                source_type="aptitude",
                topic="Quantitative",
                difficulty=d,
                question_text=f"Sample difficulty {d} question?",
                options_json={"A": "1", "B": "2", "C": "3", "D": "4"},
                correct_option="A",
                explanation="Option A is correct.",
            )
        )
    db.commit()


def test_adaptive_difficulty_and_timer(test_db_session):
    _seed_apt(test_db_session)
    sess, q1 = aptitude_engine.start_session(test_db_session, user_id=1, total_questions=4, time_limit_seconds=120)
    assert q1 is not None
    assert sess.current_difficulty == 2
    assert aptitude_engine.remaining_seconds(sess) > 0

    # Force timeout check
    sess.started_at -= 150
    assert aptitude_engine.remaining_seconds(sess) == 0
    summary = aptitude_engine.compute_summary(sess)
    assert summary["timed_out"] is True
    aptitude_engine.close_session(sess.session_id)
