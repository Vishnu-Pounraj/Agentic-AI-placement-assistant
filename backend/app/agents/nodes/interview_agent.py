from backend.app.agents.llm_factory import invoke_json_with_repair, invoke_text_with_fallback
from backend.app.agents.prompts.agent_prompts import INTERVIEW_EVAL_SYSTEM, INTERVIEW_TURN_SYSTEM
from backend.app.agents.prompts.common import language_instruction
from backend.app.agents.state import PrepPilotState


def interview_agent_node(state: PrepPilotState) -> PrepPilotState:
    company = state.get("company_name") or "General Tech"
    role = state.get("role_title") or "Software Engineer"
    lang = state.get("language", "en")
    history = state.get("interview_history") or []
    action = state.get("action") or "turn"
    resume_snippet = (state.get("resume_text") or "")[:1500]

    formatted_history = "\n".join(
        f"{item.get('role', 'candidate').upper()}: {item.get('content', '')}"
        for item in history
    )

    if action == "evaluate":
        user_msg = (
            f"Company: {company}\nRole: {role}\nLanguage: {lang}\n"
            f"Transcript:\n{formatted_history or 'No answers provided.'}"
        )
        data = invoke_json_with_repair(system_prompt=INTERVIEW_EVAL_SYSTEM, user_prompt=user_msg)
        if not isinstance(data, dict):
            data = {
                "overall_score": 60,
                "communication_score": 60,
                "technical_score": 60,
                "confidence_score": 60,
                "strengths": ["Attempted the mock interview"],
                "improvements": ["Provide deeper technical examples"],
                "summary": "Evaluation completed.",
            }
        return {
            "structured_output": data,
            "response_text": str(data.get("summary") or "Interview evaluation ready."),
        }

    system = INTERVIEW_TURN_SYSTEM.format(
        company_name=company,
        role_title=role,
        lang_rule=language_instruction(lang),
    )
    user_msg = (
        f"Candidate Resume Summary:\n{resume_snippet or 'N/A'}\n\n"
        f"Interview History so far:\n{formatted_history or '(Start of interview — ask a warm opening technical/intro question.)'}\n\n"
        f"Candidate Latest Input:\n{state.get('query') or 'Start the interview.'}"
    )
    reply = invoke_text_with_fallback(
        system_prompt=system,
        user_prompt=user_msg,
        multilingual=(lang in ("ta", "bilingual")),
    )
    return {"response_text": reply, "structured_output": {"action": "turn"}}
