from backend.app.agents.llm_factory import invoke_json_with_repair
from backend.app.agents.prompts.agent_prompts import COMPANY_SYSTEM
from backend.app.agents.state import PrepPilotState


def company_agent_node(state: PrepPilotState) -> PrepPilotState:
    company = state.get("company_name") or "TCS"
    role = state.get("role_title") or "Software Engineer"
    skills = state.get("resume_skills") or ["Python", "SQL", "OOP", "DSA"]

    user_msg = (
        f"Prepare a tailored placement guide and 5 practice questions for:\n"
        f"Company: {company}\n"
        f"Role: {role}\n"
        f"Candidate Skills: {', '.join(skills[:15])}\n"
        f"Include a mix of aptitude, coding, technical, and HR round questions."
    )
    data = invoke_json_with_repair(system_prompt=COMPANY_SYSTEM, user_prompt=user_msg)
    if not isinstance(data, dict):
        data = {"company_name": company, "exam_pattern": "", "focus_topics": [], "questions": []}
    return {
        "structured_output": data,
        "response_text": f"Prepared company pack for {company} ({role}).",
    }
