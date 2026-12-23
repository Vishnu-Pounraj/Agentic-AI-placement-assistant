from backend.app.agents.llm_factory import invoke_text_with_fallback
from backend.app.agents.prompts.agent_prompts import RESUME_SYSTEM
from backend.app.agents.prompts.common import language_instruction
from backend.app.agents.state import PrepPilotState


def resume_agent_node(state: PrepPilotState) -> PrepPilotState:
    lang = state.get("language", "en")
    chunks = state.get("retrieved_chunks") or []
    context = "\n---\n".join(chunks) if chunks else (state.get("resume_text") or "")[:3500]
    query = state.get("query") or "Summarize this resume's strengths and top 3 improvements."

    system = RESUME_SYSTEM.format(lang_rule=language_instruction(lang))
    user_msg = f"Resume Context:\n{context}\n\nQuestion:\n{query}"
    answer = invoke_text_with_fallback(
        system_prompt=system,
        user_prompt=user_msg,
        multilingual=(lang in ("ta", "bilingual")),
    )
    return {"response_text": answer, "structured_output": {"chunks_used": len(chunks)}}
