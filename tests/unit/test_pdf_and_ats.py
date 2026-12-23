import pytest
from fastapi import HTTPException

from backend.app.services.ats_service import calculate_ats_score
from backend.app.services.pdf_service import validate_and_save_pdf
from backend.app.services.skill_extractor import extract_skills

STRONG_RESUME = """
Summary
Motivated Computer Science student targeting Software Engineer and AI/ML roles.
Contact: student@example.com | +91 9876543210 | github.com/student | linkedin.com/in/student

Education
B.E. Computer Science and Engineering, CGPA 8.9/10

Skills
Python, FastAPI, SQL, MySQL, React, JavaScript, Machine Learning, Scikit-learn, Pandas, NumPy,
LangChain, LangGraph, RAG, Docker, Git, Data Structures, Algorithms, OOP, DBMS, REST API

Projects
- Built an AI Placement Assistant using FastAPI, React, and LangGraph serving 200+ users.
- Optimized MySQL queries and reduced API latency by 40%.
- Deployed a Scikit-learn job matcher achieving 88% accuracy across 500 records.

Experience
Software Intern: Developed REST APIs, automated testing, and improved reliability by 3x.

Certifications
AWS Cloud Foundations, Python for Data Science.
"""

WEAK_RESUME = "Hello I am a student looking for a job. I know basic computer."


def test_rejects_non_pdf_extension():
    with pytest.raises(HTTPException) as exc:
        validate_and_save_pdf(1, "malware.exe", b"%PDF-1.4 fake")
    assert exc.value.status_code == 400


def test_rejects_fake_pdf_magic_bytes():
    with pytest.raises(HTTPException) as exc:
        validate_and_save_pdf(1, "resume.pdf", b"not actually a pdf file")
    assert exc.value.status_code == 400


def test_skill_extraction_and_synonyms():
    skills = extract_skills("Built REST APIs with sklearn, postgres, js, dsa, and FastAPI.")
    names = {s["skill_name"] for s in skills}
    assert {"Scikit-learn", "PostgreSQL", "JavaScript", "Data Structures", "FastAPI"}.issubset(names)


def test_ats_score_strong_beats_weak():
    strong_skills = extract_skills(STRONG_RESUME)
    weak_skills = extract_skills(WEAK_RESUME)
    s_score, s_break = calculate_ats_score(STRONG_RESUME, strong_skills, target_role="AI/ML Engineer")
    w_score, w_break = calculate_ats_score(WEAK_RESUME, weak_skills, target_role="AI/ML Engineer")
    assert 0 <= w_score < s_score <= 100
    assert s_score >= 70
    assert sum(v["score"] for v in s_break["components"].values()) == pytest.approx(s_score, abs=0.05)
    assert len(w_break["tips"]) > 0
