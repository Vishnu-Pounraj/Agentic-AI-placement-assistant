from backend.app.core.database import Base
from backend.app.models.resume import Resume, ResumeSkill
from backend.app.models.user import StudentProfile, User


def test_db_tables_and_cascade_delete(test_db_session):
    assert len(Base.metadata.tables) == 15

    user = User(full_name="தமிழ் மாணவர்", email="ta@test.local", password_hash="hash")
    test_db_session.add(user)
    test_db_session.flush()

    profile = StudentProfile(user_id=user.id, bio="வேலைவாய்ப்பு பயிற்சி", preferred_language="ta")
    resume = Resume(user_id=user.id, original_filename="r.pdf", stored_path="x", extracted_text="Python SQL")
    test_db_session.add_all([profile, resume])
    test_db_session.flush()

    skill = ResumeSkill(resume_id=resume.id, skill_name="Python", category="programming", frequency=2)
    test_db_session.add(skill)
    test_db_session.commit()

    # Verify Tamil Unicode round-trip
    saved_user = test_db_session.query(User).filter(User.email == "ta@test.local").first()
    assert saved_user.full_name == "தமிழ் மாணவர்"
    assert saved_user.profile.bio == "வேலைவாய்ப்பு பயிற்சி"

    # Verify cascade delete
    test_db_session.delete(saved_user)
    test_db_session.commit()
    assert test_db_session.query(StudentProfile).count() == 0
    assert test_db_session.query(Resume).count() == 0
    assert test_db_session.query(ResumeSkill).count() == 0
