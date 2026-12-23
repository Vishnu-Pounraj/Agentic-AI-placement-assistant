from backend.app.core.database import Base
from backend.app.core.security import hash_password, verify_password
from backend.app.services.gamification_service import calculate_level


def test_all_15_tables_registered():
    expected_tables = {
        "users",
        "student_profiles",
        "resumes",
        "resume_skills",
        "job_descriptions",
        "job_matches",
        "mcq_questions",
        "quiz_results",
        "company_questions",
        "interview_results",
        "daily_tasks",
        "xp_history",
        "achievements",
        "applications",
        "study_progress",
    }
    assert expected_tables == set(Base.metadata.tables.keys())


def test_password_hashing():
    raw = "StrongPass@123"
    hashed = hash_password(raw)
    assert hashed != raw
    assert verify_password(raw, hashed) is True
    assert verify_password("WrongPass", hashed) is False


def test_level_formula():
    assert calculate_level(0) == 1
    assert calculate_level(99) == 1
    assert calculate_level(100) == 2
    assert calculate_level(399) == 2
    assert calculate_level(400) == 3
    assert calculate_level(900) == 4


def test_signup_login_me_and_profile_flow(client):
    signup_resp = client.post(
        "/api/auth/signup",
        json={
            "full_name": "Brunda Hasini",
            "email": "brunda@example.com",
            "password": "Password123",
            "preferred_language": "bilingual",
        },
    )
    assert signup_resp.status_code == 201
    data = signup_resp.json()
    token = data["access_token"]
    assert data["user"]["email"] == "brunda@example.com"
    assert data["user"]["profile"]["current_streak"] == 1
    assert data["user"]["profile"]["xp_total"] == 10

    # Duplicate signup -> 409
    dup_resp = client.post(
        "/api/auth/signup",
        json={
            "full_name": "Duplicate",
            "email": "brunda@example.com",
            "password": "Password123",
        },
    )
    assert dup_resp.status_code == 409

    # Wrong password -> 401
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "brunda@example.com", "password": "wrong"},
    )
    assert bad_login.status_code == 401

    # Valid /me with Bearer token
    headers = {"Authorization": f"Bearer {token}"}
    me_resp = client.get("/api/auth/me", headers=headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["full_name"] == "Brunda Hasini"

    # Update profile including Tamil Unicode bio
    upd_resp = client.put(
        "/api/profile",
        headers=headers,
        json={
            "college": "Anna University",
            "target_role": "AI/ML Engineer",
            "target_companies": ["Zoho", "TCS"],
            "bio": "நான் AI/ML வேலைக்கு தயாராகிறேன்.",
        },
    )
    assert upd_resp.status_code == 200
    updated = upd_resp.json()
    assert updated["profile"]["college"] == "Anna University"
    assert updated["profile"]["target_companies"] == ["Zoho", "TCS"]
    assert "தயாராகிறேன்" in updated["profile"]["bio"]

    # Unauthenticated /me -> 401
    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401
