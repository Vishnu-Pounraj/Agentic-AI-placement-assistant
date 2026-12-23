"""Shared TypedDict state for the PrepPilot LangGraph multi-agent workflow."""

from typing import Any, Literal, TypedDict


class PrepPilotState(TypedDict, total=False):
    user_id: int
    intent: Literal["resume", "mcq", "roadmap", "company", "interview", "career", "chat"]
    language: Literal["en", "ta", "bilingual"]
    query: str
    resume_id: int | None
    resume_text: str
    resume_skills: list[str]
    retrieved_chunks: list[str]
    job_description: str
    match_score: float
    missing_skills: list[str]
    company_name: str
    role_title: str
    topic: str
    difficulty: str
    count: int
    weeks: int
    interview_history: list[dict[str, str]]
    action: str  # e.g., 'turn' or 'evaluate' for interview agent
    response_text: str
    structured_output: dict[str, Any] | list[Any]
    error: str | None
