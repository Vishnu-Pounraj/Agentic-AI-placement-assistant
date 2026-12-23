"""Deterministic, explainable ATS-style scoring (0–100 points)."""

import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ACTION_VERBS = {
    "built", "developed", "designed", "implemented", "created", "optimized",
    "deployed", "automated", "analyzed", "improved", "reduced", "increased",
    "integrated", "led", "architected", "engineered", "trained", "evaluated",
    "achieved", "launched", "streamlined", "resolved",
}

SECTIONS = {
    "summary": r"\b(summary|objective|profile|about)\b",
    "education": r"\b(education|academic|b\.e|b\.tech|m\.tech|b\.sc|cgpa)\b",
    "skills": r"\b(skills|technologies|tech stack|tools)\b",
    "projects": r"\b(projects|academic projects|personal projects)\b",
    "experience": r"\b(experience|internship|intern|employment|work history)\b",
    "certifications": r"\b(certifications|certificates|achievements|awards)\b",
}

BASELINE_ROLE_CORPUS = (
    "python java sql javascript fastapi react machine learning data structures algorithms "
    "oop dbms operating systems computer networks git docker rest api cloud problem solving "
    "software engineer project deployed testing optimization"
)


def calculate_ats_score(
    extracted_text: str,
    extracted_skills: list[dict],
    target_role: str | None = None,
) -> tuple[float, dict]:
    """Compute explainable ATS score (0-100) + breakdown + actionable tips."""
    text = extracted_text or ""
    lowered = text.lower()
    words = re.findall(r"\b\w+\b", lowered)
    word_count = len(words)
    tips: list[str] = []

    # 1. Skill Coverage (30 pts)
    skill_count = len(extracted_skills)
    skill_score = round(min(30.0, skill_count * 2.5), 2)
    if skill_count < 8:
        tips.append("Add more concrete technical skills (languages, frameworks, DBs, CS fundamentals).")

    # 2. Section Completeness (20 pts)
    found_sections = [k for k, pat in SECTIONS.items() if re.search(pat, lowered)]
    section_score = round((len(found_sections) / len(SECTIONS)) * 20.0, 2)
    missing_sections = [k for k in SECTIONS if k not in found_sections]
    if missing_sections:
        tips.append(f"Add missing sections: {', '.join(s.title() for s in missing_sections)}.")

    # 3. Action Verbs & Quantified Impact (20 pts)
    used_verbs = [v for v in ACTION_VERBS if re.search(rf"\b{v}\b", lowered)]
    metric_hits = re.findall(r"(\d+\s*%|\d+\+|\b\d+x\b|\b\d+\s*(users|ms|seconds|projects|models|records))", lowered)
    verb_pts = min(10.0, len(used_verbs) * 1.25)
    metric_pts = min(10.0, len(metric_hits) * 2.5)
    impact_score = round(verb_pts + metric_pts, 2)
    if len(used_verbs) < 5:
        tips.append("Start bullet points with strong action verbs like 'Built', 'Optimized', or 'Deployed'.")
    if len(metric_hits) < 2:
        tips.append("Add measurable impact numbers (e.g., 'reduced latency by 30%', 'handled 500+ records').")

    # 4. Formatting & Contact Info (15 pts)
    has_email = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text))
    has_phone = bool(re.search(r"(\+?\d{1,3}[\s-]?)?\d{10}\b", text))
    has_links = bool(re.search(r"(github\.com|linkedin\.com)", lowered))
    length_pts = 6.0 if 250 <= word_count <= 950 else (3.5 if 120 <= word_count <= 1200 else 1.5)
    contact_pts = (3.0 if has_email else 0.0) + (3.0 if has_phone else 0.0) + (3.0 if has_links else 0.0)
    formatting_score = round(length_pts + contact_pts, 2)
    if not has_email or not has_phone:
        tips.append("Include both a valid email address and phone number in the header.")
    if not has_links:
        tips.append("Add GitHub and LinkedIn profile links.")
    if word_count < 250:
        tips.append("Resume looks brief (<250 words). Expand project details and technical outcomes.")
    elif word_count > 950:
        tips.append("Resume is quite long (>950 words). Trim to 1–2 concise pages.")

    # 5. Role Keyword Alignment (15 pts)
    reference = f"{BASELINE_ROLE_CORPUS} {target_role or ''}".strip().lower()
    if text.strip():
        try:
            vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
            mat = vec.fit_transform([reference, lowered])
            sim = float(cosine_similarity(mat[0:1], mat[1:2])[0][0])
            alignment_score = round(min(15.0, sim * 35.0), 2)
        except ValueError:
            alignment_score = 0.0
    else:
        alignment_score = 0.0

    total = round(min(100.0, skill_score + section_score + impact_score + formatting_score + alignment_score), 2)

    breakdown = {
        "total_score": total,
        "word_count": word_count,
        "skills_detected": skill_count,
        "sections_found": found_sections,
        "sections_missing": missing_sections,
        "action_verbs_count": len(used_verbs),
        "metrics_count": len(metric_hits),
        "components": {
            "skill_coverage": {"score": skill_score, "max": 30},
            "section_completeness": {"score": section_score, "max": 20},
            "action_and_impact": {"score": impact_score, "max": 20},
            "formatting_and_contact": {"score": formatting_score, "max": 15},
            "role_alignment": {"score": alignment_score, "max": 15},
        },
        "tips": tips[:6],
    }
    return total, breakdown
