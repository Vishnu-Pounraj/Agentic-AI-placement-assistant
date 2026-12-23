"""Hybrid Job Description Matching: TF-IDF + Canonical Skill Overlap + Optional Local Embeddings."""

import math
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.app.services.skill_extractor import canonicalize_skill_list, extract_skills


def _cosine_vectors(v1: list[float], v2: list[float]) -> float:
    dot = sum(a * b for a, b in zip(v1, v2))
    n1 = math.sqrt(sum(a * a for a in v1))
    n2 = math.sqrt(sum(b * b for b in v2))
    if n1 == 0 or n2 == 0:
        return 0.0
    return max(0.0, min(1.0, dot / (n1 * n2)))


def compute_job_match(
    resume_text: str,
    resume_skills: list[str],
    jd_text: str,
    jd_required_skills: list[str] | None = None,
    use_embeddings: bool = True,
) -> dict:
    """Compute hybrid match score (0-100), matched skills, and missing skills."""
    r_text = (resume_text or "").strip()
    j_text = (jd_text or "").strip()

    # 1. TF-IDF Cosine Similarity
    tfidf_pct = 0.0
    if r_text and j_text:
        try:
            vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
            mat = vec.fit_transform([r_text, j_text])
            tfidf_pct = round(float(cosine_similarity(mat[0:1], mat[1:2])[0][0]) * 100.0, 2)
        except ValueError:
            tfidf_pct = 0.0

    # 2. Skill Overlap
    res_set = canonicalize_skill_list(resume_skills)
    if jd_required_skills:
        req_set = canonicalize_skill_list(jd_required_skills)
    else:
        req_set = {s["skill_name"] for s in extract_skills(j_text)}

    res_lower_map = {s.lower(): s for s in res_set}
    matched: list[str] = []
    missing: list[str] = []
    for req in sorted(req_set):
        if req.lower() in res_lower_map:
            matched.append(req)
        else:
            missing.append(req)

    skill_pct = round((len(matched) / len(req_set)) * 100.0, 2) if req_set else tfidf_pct

    # 3. Optional Local Multilingual Semantic Similarity (falls back gracefully)
    semantic_pct: float | None = None
    if use_embeddings and r_text and j_text:
        try:
            from backend.app.agents.llm_factory import get_embeddings

            emb = get_embeddings()
            vecs = emb.embed_documents([r_text[:3000], j_text[:3000]])
            semantic_pct = round(_cosine_vectors(vecs[0], vecs[1]) * 100.0, 2)
        except Exception:
            semantic_pct = None

    if semantic_pct is not None:
        final_score = round(0.35 * tfidf_pct + 0.40 * skill_pct + 0.25 * semantic_pct, 2)
    else:
        semantic_pct = 0.0
        final_score = round(0.45 * tfidf_pct + 0.55 * skill_pct, 2)

    return {
        "match_score": min(100.0, final_score),
        "tfidf_score": tfidf_pct,
        "semantic_score": semantic_pct,
        "skill_overlap_score": skill_pct,
        "matched_skills": matched,
        "missing_skills": missing,
    }
