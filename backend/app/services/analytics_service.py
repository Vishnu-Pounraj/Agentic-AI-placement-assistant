"""Analytics SQL aggregations for student performance charts."""

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.app.models.assessment import InterviewResult, QuizResult
from backend.app.models.gamification import StudyProgress, XPHistory
from backend.app.models.job import Application
from backend.app.models.resume import Resume


def build_analytics_overview(db: Session, user_id: int) -> dict:
    # Quiz & Aptitude trend
    quizzes = (
        db.query(QuizResult)
        .filter(QuizResult.user_id == user_id)
        .order_by(QuizResult.taken_at.asc())
        .all()
    )
    quiz_trend = [
        {
            "label": f"{q.quiz_type[:3].upper()} #{i + 1}",
            "score": float(q.score_percent),
            "type": q.quiz_type,
            "topic": q.topic or q.quiz_type,
        }
        for i, q in enumerate(quizzes[-15:])
    ]

    # Topic accuracy breakdown
    topic_map: dict[str, list[float]] = {}
    for q in quizzes:
        key = q.topic or q.quiz_type
        topic_map.setdefault(key, []).append(float(q.score_percent))
    weak_topics = sorted(
        [
            {"topic": k, "avg_score": round(sum(v) / len(v), 1), "attempts": len(v)}
            for k, v in topic_map.items()
        ],
        key=lambda x: x["avg_score"],
    )

    # Interviews
    interviews = (
        db.query(InterviewResult)
        .filter(InterviewResult.user_id == user_id)
        .order_by(InterviewResult.conducted_at.asc())
        .all()
    )
    interview_trend = [
        {
            "label": f"Mock #{i + 1}",
            "overall": float(ir.overall_score),
            "communication": float(ir.communication_score),
            "technical": float(ir.technical_score),
            "confidence": float(ir.confidence_score),
        }
        for i, ir in enumerate(interviews[-10:])
    ]
    avg_interview = {
        "communication": round(sum(float(i.communication_score) for i in interviews) / len(interviews), 1)
        if interviews
        else 0.0,
        "technical": round(sum(float(i.technical_score) for i in interviews) / len(interviews), 1)
        if interviews
        else 0.0,
        "confidence": round(sum(float(i.confidence_score) for i in interviews) / len(interviews), 1)
        if interviews
        else 0.0,
    }

    # XP history grouped by date
    xp_rows = (
        db.query(XPHistory)
        .filter(XPHistory.user_id == user_id)
        .order_by(XPHistory.created_at.asc())
        .all()
    )
    xp_by_day: dict[str, int] = {}
    for x in xp_rows:
        day = x.created_at.strftime("%Y-%m-%d") if x.created_at else "Today"
        xp_by_day[day] = xp_by_day.get(day, 0) + x.xp_amount
    xp_trend = [{"date": d, "xp": v} for d, v in list(xp_by_day.items())[-14:]]

    # Application funnel
    app_counts = dict(
        db.query(Application.status, func.count(Application.id))
        .filter(Application.user_id == user_id)
        .group_by(Application.status)
        .all()
    )
    stages = ["saved", "applied", "assessment", "interview", "offer", "rejected"]
    application_funnel = [{"status": s, "count": int(app_counts.get(s, 0))} for s in stages]

    # Roadmap completion
    modules = db.query(StudyProgress).filter(StudyProgress.user_id == user_id).all()
    completed_modules = sum(1 for m in modules if m.status == "completed")

    # Resumes
    best_ats = float(db.query(func.max(Resume.ats_score)).filter(Resume.user_id == user_id).scalar() or 0.0)

    return {
        "summary": {
            "total_quizzes": len(quizzes),
            "avg_quiz_score": round(sum(float(q.score_percent) for q in quizzes) / len(quizzes), 1)
            if quizzes
            else 0.0,
            "total_interviews": len(interviews),
            "avg_interview_score": round(sum(float(i.overall_score) for i in interviews) / len(interviews), 1)
            if interviews
            else 0.0,
            "best_ats_score": round(best_ats, 1),
            "roadmap_completed": completed_modules,
            "roadmap_total": len(modules),
            "applications_total": sum(app_counts.values()),
        },
        "quiz_trend": quiz_trend,
        "weak_topics": weak_topics,
        "interview_trend": interview_trend,
        "interview_rubric_avg": avg_interview,
        "xp_trend": xp_trend,
        "application_funnel": application_funnel,
    }
