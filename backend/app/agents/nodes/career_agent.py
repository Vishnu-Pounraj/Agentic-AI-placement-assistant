from backend.app.agents.llm_factory import invoke_text_with_fallback
from backend.app.agents.prompts.agent_prompts import CAREER_SYSTEM
from backend.app.agents.prompts.common import language_instruction
from backend.app.agents.state import PrepPilotState


def career_agent_node(state: PrepPilotState) -> PrepPilotState:
    lang = state.get("language", "en")
    skills = state.get("resume_skills") or []
    missing = state.get("missing_skills") or []
    jd = (state.get("job_description") or "")[:2000]
    score = state.get("match_score", 0.0)

    system = CAREER_SYSTEM.format(lang_rule=language_instruction(lang))
    user_msg = (
        f"Match Score: {score:.1f}%\n"
        f"Candidate Skills: {', '.join(skills[:20])}\n"
        f"Missing Skills: {', '.join(missing[:15]) or 'None detected'}\n"
        f"Job Description:\n{jd}"
    )
    advice = invoke_text_with_fallback(
        system_prompt=system,
        user_prompt=user_msg,
        multilingual=(lang in ("ta", "bilingual")),
    )
    return {"response_text": advice, "structured_output": {"match_score": score}}
