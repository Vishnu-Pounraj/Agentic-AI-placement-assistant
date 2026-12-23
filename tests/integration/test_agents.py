import pytest

from backend.app.agents.graph import run_agent_graph
from backend.app.agents.llm_factory import extract_json_payload
from backend.app.core.config import settings


def test_extract_json_handles_markdown_fences():
    raw = '```json\n{"roadmap_name": "Test Plan", "modules": []}\n```'
    parsed = extract_json_payload(raw)
    assert parsed["roadmap_name"] == "Test Plan"


@pytest.mark.llm
def test_live_groq_bilingual_chat():
    if not settings.GROQ_API_KEY or settings.GROQ_API_KEY.startswith("gsk_replace"):
        pytest.skip("GROQ_API_KEY not configured")
    res = run_agent_graph(
        {
            "user_id": 1,
            "intent": "chat",
            "language": "bilingual",
            "query": "Explain SQL INNER JOIN in 2 lines using Tamil and English.",
        }
    )
    assert len(res.get("response_text", "")) > 10
