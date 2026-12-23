"""Shared language instructions for English, Tamil, and Bilingual Tanglish modes."""


def language_instruction(language: str = "en") -> str:
    if language == "ta":
        return (
            "Respond strictly in clear, natural Tamil script (தமிழ்). "
            "Keep essential technical keywords (like Python, SQL, API, Binary Tree, RAG, ATS) in English for clarity."
        )
    if language == "bilingual":
        return (
            "Respond in a friendly bilingual Tamil + English explanation style. "
            "Write key explanations in easy Tamil script (தமிழ்) mixed cleanly with clear English technical terms."
        )
    return "Respond in clear, concise, professional English."
