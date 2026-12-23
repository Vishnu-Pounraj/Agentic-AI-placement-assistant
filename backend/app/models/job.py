from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base
from backend.app.models.resume import LongTextType
from backend.app.models.user import MYSQL_TABLE_ARGS


# 5. Job Descriptions
class JobDescription(Base):
    __tablename__ = "job_descriptions"
    __table_args__ = (
        Index("idx_jd_company_role", "company_name", "role_title"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    company_name: Mapped[str] = mapped_column(String(150), nullable=False)
    role_title: Mapped[str] = mapped_column(String(150), nullable=False)
    location: Mapped[str | None] = mapped_column(String(120), nullable=True)
    experience_level: Mapped[str] = mapped_column(String(60), default="Fresher / Entry")
    description_text: Mapped[str] = mapped_column(LongTextType, nullable=False)
    required_skills_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# 6. Job Matches
class JobMatch(Base):
    __tablename__ = "job_matches"
    __table_args__ = (
        Index("idx_jmatch_user", "user_id", "created_at"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    resume_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False
    )
    job_description_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False
    )
    match_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    tfidf_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"))
    semantic_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"))
    skill_overlap_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"))
    matched_skills_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    missing_skills_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    career_recommendations: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# 14. Applications (Job Application Tracker)
class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (
        Index("idx_app_user_status", "user_id", "status"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    job_description_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("job_descriptions.id", ondelete="SET NULL"), nullable=True
    )
    company_name: Mapped[str] = mapped_column(String(150), nullable=False)
    role_title: Mapped[str] = mapped_column(String(150), nullable=False)
    status: Mapped[str] = mapped_column(
        Enum(
            "saved",
            "applied",
            "assessment",
            "interview",
            "offer",
            "rejected",
            name="application_status",
        ),
        nullable=False,
        default="saved",
    )
    applied_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    follow_up_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    job_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    package_lpa: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
