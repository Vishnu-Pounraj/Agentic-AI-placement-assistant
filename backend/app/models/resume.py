from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base
from backend.app.models.user import MYSQL_TABLE_ARGS

LongTextType = Text().with_variant(LONGTEXT, "mysql")


# 3. Resumes
class Resume(Base):
    __tablename__ = "resumes"
    __table_args__ = (
        Index("idx_resumes_user_active", "user_id", "is_active"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False)
    extracted_text: Mapped[str | None] = mapped_column(LongTextType, nullable=True)
    ats_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"))
    ats_breakdown_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_indexed_rag: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    chroma_collection: Mapped[str | None] = mapped_column(String(120), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    skills: Mapped[list["ResumeSkill"]] = relationship(
        back_populates="resume", cascade="all, delete-orphan"
    )


# 4. Resume Skills
class ResumeSkill(Base):
    __tablename__ = "resume_skills"
    __table_args__ = (
        UniqueConstraint("resume_id", "skill_name", name="uq_resume_skill"),
        Index("idx_rskills_name", "skill_name"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    resume_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False
    )
    skill_name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[str] = mapped_column(
        Enum(
            "programming",
            "framework",
            "database",
            "ml_ai",
            "cloud_devops",
            "cs_core",
            "soft_skill",
            "other",
            name="skill_category",
        ),
        default="other",
    )
    proficiency_hint: Mapped[str] = mapped_column(
        Enum("mentioned", "intermediate", "strong", name="skill_proficiency"),
        default="mentioned",
    )
    frequency: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    resume: Mapped["Resume"] = relationship(back_populates="skills")
