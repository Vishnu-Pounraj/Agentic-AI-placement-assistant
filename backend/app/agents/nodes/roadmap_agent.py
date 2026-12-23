from backend.app.agents.llm_factory import invoke_json_with_repair
from backend.app.agents.prompts.agent_prompts import ROADMAP_SYSTEM
from backend.app.agents.state import PrepPilotState


def roadmap_agent_node(state: PrepPilotState) -> PrepPilotState:
    role = state.get("role_title") or "Software Engineer"
    skills = state.get("resume_skills") or []
    missing = state.get("missing_skills") or []
    weeks = max(1, min(12, int(state.get("weeks") or 4)))

    user_msg = (
        f"Create a {weeks}-week personalized placement preparation roadmap.\n"
        f"Target Role: {role}\n"
        f"Current Skills: {', '.join(skills[:20]) or 'Beginner / General CS'}\n"
        f"Skill Gaps to Close: {', '.join(missing[:15]) or 'DSA, SQL, System Design basics, HR prep'}"
    )
    data = invoke_json_with_repair(system_prompt=ROADMAP_SYSTEM, user_prompt=user_msg)
    if not isinstance(data, dict):
        data = {"roadmap_name": f"{weeks}-Week {role} Plan", "modules": []}
    return {
        "structured_output": data,
        "response_text": f"Generated roadmap '{data.get('roadmap_name', role)}' with {len(data.get('modules', []))} modules.",
    }
