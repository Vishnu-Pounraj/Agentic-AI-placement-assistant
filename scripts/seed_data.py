"""Idempotent seed script for company questions, aptitude bank, sample JDs, and demo students."""

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.core.config import settings
from backend.app.core.database import SessionLocal
from backend.app.core.security import hash_password
from backend.app.models import (
    CompanyQuestion,
    JobDescription,
    MCQQuestion,
    StudentProfile,
    User,
)

DEMO_STUDENTS = [
    ("Ananya Krishnan", "ananya.demo@preppilot.local", "Data Scientist", 1250, 4, 9, "bilingual"),
    ("Karthik Raja", "karthik.demo@preppilot.local", "Backend Developer", 920, 4, 6, "ta"),
    ("Priya Nair", "priya.demo@preppilot.local", "AI/ML Engineer", 680, 3, 5, "en"),
    ("Arjun Sundaram", "arjun.demo@preppilot.local", "Full Stack Developer", 410, 3, 3, "bilingual"),
    ("Divya Bharathi", "divya.demo@preppilot.local", "Software Engineer", 180, 2, 2, "en"),
]


def load_json(filename: str) -> list[dict]:
    path = settings.data_dir / filename
    return json.loads(path.read_text(encoding="utf-8"))


def seed_all() -> None:
    db = SessionLocal()
    try:
        # 1. Company Questions
        if db.query(CompanyQuestion).count() == 0:
            for item in load_json("seed_company_questions.json"):
                db.add(CompanyQuestion(**item, source_tag="seeded"))
            print("[OK] Seeded company_questions")
        else:
            print("[SKIP] company_questions already populated")

        # 2. Aptitude Bank (stored in mcq_questions with source_type='aptitude')
        if db.query(MCQQuestion).filter(MCQQuestion.source_type == "aptitude").count() == 0:
            for item in load_json("seed_aptitude_bank.json"):
                db.add(MCQQuestion(**item, source_type="aptitude", user_id=None, resume_id=None))
            print("[OK] Seeded aptitude questions in mcq_questions")
        else:
            print("[SKIP] aptitude questions already populated")

        # 3. Sample Job Descriptions
        if db.query(JobDescription).count() == 0:
            for item in load_json("seed_job_descriptions.json"):
                db.add(JobDescription(**item, user_id=None))
            print("[OK] Seeded job_descriptions")
        else:
            print("[SKIP] job_descriptions already populated")

        # 4. Demo Students (for realistic leaderboard right away)
        added_users = 0
        for name, email, role, xp, level, streak, lang in DEMO_STUDENTS:
            if db.query(User).filter(User.email == email).first():
                continue
            user = User(
                full_name=name,
                email=email,
                password_hash=hash_password("DemoPass@123"),
                role="student",
            )
            db.add(user)
            db.flush()
            db.add(
                StudentProfile(
                    user_id=user.id,
                    college="PrepPilot Demo University",
                    degree="B.E.",
                    branch="Computer Science",
                    graduation_year=2027,
                    target_role=role,
                    preferred_language=lang,
                    xp_total=xp,
                    current_level=level,
                    current_streak=streak,
                    longest_streak=streak,
                    last_active_date=date.today(),
                )
            )
            added_users += 1
        print(f"[OK] Added {added_users} demo leaderboard students (password: DemoPass@123)")

        db.commit()
        print("[DONE] Seeding complete.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_all()
