from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    CHAR,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    JSON,
    Numeric,
    SmallInteger,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base
from backend.app.models.user import MYSQL_TABLE_ARGS


# 7. MCQ Questions (resume-based MCQs + adaptive aptitude bank)
class MCQQuestion(Base):
    __tablename__ = "mcq_questions"
    __table_args__ = (
        Index("idx_mcq_source_topic_diff", "source_type", "topic", "difficulty"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True
    )
    resume_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True
    )
    source_type: Mapped[str] = mapped_column(
        Enum("resume_mcq", "aptitude", "topic_practice", name="mcq_source_type"),
        nullable=False,
        default="resume_mcq",
    )
    topic: Mapped[str] = mapped_column(String(120), nullable=False)
    difficulty: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=2)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    options_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    correct_option: Mapped[str] = mapped_column(CHAR(1), nullable=False)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# 8. Quiz Results
class QuizResult(Base):
    __tablename__ = "quiz_results"
    __table_args__ = (
        Index("idx_qres_user_type", "user_id", "quiz_type", "taken_at"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    resume_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True
    )
    quiz_type: Mapped[str] = mapped_column(
        Enum("resume_mcq", "aptitude", "topic_practice", name="quiz_type"),
        nullable=False,
    )
    topic: Mapped[str | None] = mapped_column(String(120), nullable=True)
    total_questions: Mapped[int] = mapped_column(Integer, nullable=False)
    correct_answers: Mapped[int] = mapped_column(Integer, nullable=False)
    score_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    avg_difficulty: Mapped[Decimal] = mapped_column(Numeric(3, 2), default=Decimal("2.00"))
    time_taken_seconds: Mapped[int] = mapped_column(Integer, default=0)
    details_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    xp_awarded: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    taken_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# 9. Company Questions
class CompanyQuestion(Base):
    __tablename__ = "company_questions"
    __table_args__ = (
        Index("idx_comp_lookup", "company_name", "round_type", "difficulty"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_name: Mapped[str] = mapped_column(String(150), nullable=False)
    role_title: Mapped[str] = mapped_column(String(150), default="Software Engineer")
    round_type: Mapped[str] = mapped_column(
        Enum("aptitude", "coding", "technical", "hr", "system_design", name="round_type"),
        nullable=False,
    )
    difficulty: Mapped[str] = mapped_column(
        Enum("easy", "medium", "hard", name="comp_difficulty"),
        default="medium",
    )
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    ideal_answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    hints_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    source_tag: Mapped[str] = mapped_column(String(60), default="seeded")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# 10. Interview Results
class InterviewResult(Base):
    __tablename__ = "interview_results"
    __table_args__ = (
        Index("idx_ires_user", "user_id", "conducted_at"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    resume_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True
    )
    company_name: Mapped[str] = mapped_column(String(150), default="General")
    role_title: Mapped[str] = mapped_column(String(150), default="Software Engineer")
    interview_mode: Mapped[str] = mapped_column(
        Enum("text", "voice", name="interview_mode"),
        nullable=False,
        default="text",
    )
    language: Mapped[str] = mapped_column(
        Enum("en", "ta", "bilingual", name="interview_lang"),
        nullable=False,
        default="en",
    )
    transcript_json: Mapped[list] = mapped_column(JSON, nullable=False)
    overall_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"))
    communication_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"))
    technical_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"))
    confidence_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"))
    strengths_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    improvements_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    xp_awarded: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    conducted_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
