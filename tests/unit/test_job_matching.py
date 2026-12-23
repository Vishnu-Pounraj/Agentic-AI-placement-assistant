from backend.app.services.matching_service import compute_job_match


def test_matching_jd_beats_unrelated_jd():
    resume_text = (
        "Python developer skilled in FastAPI, MySQL, REST API, Data Structures, Algorithms, Git, and Docker. "
        "Built backend microservices and optimized SQL queries."
    )
    resume_skills = ["Python", "FastAPI", "MySQL", "REST API", "Data Structures", "Algorithms", "Git", "Docker"]

    good_jd = "Seeking Python backend engineer experienced with FastAPI, MySQL, REST API, Git, and OOP."
    bad_jd = "Looking for Android Kotlin developer experienced with Jetpack Compose, Swift, and iOS graphics."

    good = compute_job_match(
        resume_text, resume_skills, good_jd,
        jd_required_skills=["Python", "FastAPI", "MySQL", "REST API", "Git", "OOP"],
        use_embeddings=False,
    )
    bad = compute_job_match(
        resume_text, resume_skills, bad_jd,
        jd_required_skills=["Kotlin", "Swift", "Android"],
        use_embeddings=False,
    )
    assert good["match_score"] > bad["match_score"]
    assert "OOP" in good["missing_skills"]
    assert "Python" in good["matched_skills"]
