"""Local skill extraction using curated taxonomy + synonym mapping + fuzzy matching."""

import json
import re
from functools import lru_cache
from backend.app.core.config import settings

CATEGORIES = [
    "programming",
    "framework",
    "database",
    "ml_ai",
    "cloud_devops",
    "cs_core",
    "soft_skill",
]


@lru_cache(maxsize=1)
def load_taxonomy() -> dict:
    path = settings.data_dir / "skills_taxonomy.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _build_lookup() -> tuple[dict[str, str], dict[str, str]]:
    taxonomy = load_taxonomy()
    canonical_to_cat: dict[str, str] = {}
    alias_to_canonical: dict[str, str] = {}

    for cat in CATEGORIES:
        for skill in taxonomy.get(cat, []):
            canonical_to_cat[skill] = cat
            alias_to_canonical[skill.lower()] = skill

    for alias, canonical in taxonomy.get("synonyms", {}).items():
        if canonical in canonical_to_cat:
            alias_to_canonical[alias.lower()] = canonical

    return canonical_to_cat, alias_to_canonical


def extract_skills(text: str) -> list[dict]:
    """Return list of {skill_name, category, frequency, proficiency_hint}."""
    if not text:
        return []

    canonical_to_cat, alias_to_canonical = _build_lookup()
    lowered = text.lower()
    counts: dict[str, int] = {}

    # Sort longest first so multi-word skills match cleanly
    for alias in sorted(alias_to_canonical.keys(), key=len, reverse=True):
        canonical = alias_to_canonical[alias]
        # Safe word boundary regex supporting symbols like C++, C#, Node.js
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(alias) + r"(?![a-zA-Z0-9])"
        matches = re.findall(pattern, lowered)
        if matches:
            counts[canonical] = counts.get(canonical, 0) + len(matches)

    results = []
    for skill, freq in sorted(counts.items(), key=lambda x: (-x[1], x[0])):
        hint = "strong" if freq >= 4 else "intermediate" if freq >= 2 else "mentioned"
        results.append(
            {
                "skill_name": skill,
                "category": canonical_to_cat.get(skill, "other"),
                "frequency": freq,
                "proficiency_hint": hint,
            }
        )
    return results


def canonicalize_skill_list(skills: list[str]) -> set[str]:
    _, alias_to_canonical = _build_lookup()
    out: set[str] = set()
    for s in skills or []:
        key = s.strip().lower()
        if not key:
            continue
        out.add(alias_to_canonical.get(key, s.strip()))
    return out
