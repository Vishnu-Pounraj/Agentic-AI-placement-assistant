from backend.app.agents.llm_factory import invoke_json_with_repair
from backend.app.agents.prompts.agent_prompts import MCQ_SYSTEM
from backend.app.agents.state import PrepPilotState


def mcq_agent_node(state: PrepPilotState) -> PrepPilotState:
    skills = state.get("resume_skills") or ["Python", "SQL", "Data Structures"]
    topic = state.get("topic") or ", ".join(skills[:5])
    difficulty = state.get("difficulty") or "medium"
    count = max(1, min(10, int(state.get("count") or 5)))
    snippet = (state.get("resume_text") or "")[:2000]

    user_msg = (
        f"Generate exactly {count} multiple-choice questions.\n"
        f"Candidate Skills: {', '.join(skills[:15])}\n"
        f"Focus Topic: {topic}\n"
        f"Difficulty Level: {difficulty}\n"
        f"Resume Snippet:\n{snippet}"
    )
    data = invoke_json_with_repair(system_prompt=MCQ_SYSTEM, user_prompt=user_msg)
    questions = data if isinstance(data, list) else data.get("questions", [])
    valid = []
    for q in questions[:count]:
        opts = q.get("options") or q.get("options_json") or {}
        ans = str(q.get("correct_option", "A")).strip().upper()[:1]
        if ans not in ("A", "B", "C", "D") or not q.get("question_text"):
            continue
        diff = int(q.get("difficulty", 2)) if str(q.get("difficulty", 2)).isdigit() else 2
        valid.append(
            {
                "topic": str(q.get("topic") or topic)[:120],
                "difficulty": max(1, min(5, diff)),
                "question_text": str(q["question_text"]),
                "options": {k: str(opts.get(k, f"Option {k}")) for k in ("A", "B", "C", "D")},
                "correct_option": ans,
                "explanation": str(q.get("explanation") or ""),
            }
        )
    return {
        "structured_output": valid,
        "response_text": f"Generated {len(valid)} resume-based MCQ questions.",
    }
