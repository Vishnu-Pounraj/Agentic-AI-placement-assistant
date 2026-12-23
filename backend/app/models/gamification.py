from datetime import date, datetime
from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    JSON,
    SmallInteger,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base
from backend.app.models.user import MYSQL_TABLE_ARGS


# 11. Daily Tasks
class DailyTask(Base):
    __tablename__ = "daily_tasks"
    __table_args__ = (
        Index("idx_dtasks_user_date", "user_id", "task_date"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    task_date: Mapped[date] = mapped_column(Date, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    task_type: Mapped[str] = mapped_column(
        Enum(
            "resume",
            "mcq",
            "aptitude",
            "interview",
            "company",
            "roadmap",
            "chat",
            name="daily_task_type",
        ),
        nullable=False,
    )
    target_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    completed_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    xp_reward: Mapped[int] = mapped_column(Integer, nullable=False, default=25)
    is_completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


# 12. XP History
class XPHistory(Base):
    __tablename__ = "xp_history"
    __table_args__ = (
        Index("idx_xp_user_time", "user_id", "created_at"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    activity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    xp_amount: Mapped[int] = mapped_column(Integer, nullable=False)
    reference_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# 13. Achievements (Earned Badges)
class Achievement(Base):
    __tablename__ = "achievements"
    __table_args__ = (
        UniqueConstraint("user_id", "badge_code", name="uq_user_badge"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    badge_code: Mapped[str] = mapped_column(String(80), nullable=False)
    badge_name: Mapped[str] = mapped_column(String(120), nullable=False)
    badge_description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    badge_icon: Mapped[str] = mapped_column(String(60), default="award")
    unlocked_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# 15. Study Progress (Roadmap Weeks/Modules)
class StudyProgress(Base):
    __tablename__ = "study_progress"
    __table_args__ = (
        Index("idx_sp_user_week", "user_id", "week_number"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    roadmap_name: Mapped[str] = mapped_column(String(160), nullable=False)
    week_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    module_title: Mapped[str] = mapped_column(String(200), nullable=False)
    topic_focus: Mapped[str | None] = mapped_column(String(150), nullable=True)
    resources_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(
        Enum("pending", "in_progress", "completed", name="study_status"),
        nullable=False,
        default="pending",
    )
    progress_percent: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
