"""PrepPilot SQLAlchemy ORM models (all 15 MySQL tables)."""

from backend.app.models.assessment import (
    CompanyQuestion,
    InterviewResult,
    MCQQuestion,
    QuizResult,
)
from backend.app.models.gamification import (
    Achievement,
    DailyTask,
    StudyProgress,
    XPHistory,
)
from backend.app.models.job import Application, JobDescription, JobMatch
from backend.app.models.resume import Resume, ResumeSkill
from backend.app.models.user import StudentProfile, User

__all__ = [
    "User",
    "StudentProfile",
    "Resume",
    "ResumeSkill",
    "JobDescription",
    "JobMatch",
    "MCQQuestion",
    "QuizResult",
    "CompanyQuestion",
    "InterviewResult",
    "DailyTask",
    "XPHistory",
    "Achievement",
    "Application",
    "StudyProgress",
]
