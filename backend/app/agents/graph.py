"""LangGraph multi-agent supervisor graph routing across all 6 PrepPilot agents + Chat."""

from langgraph.graph import END, START, StateGraph

from backend.app.agents.llm_factory import invoke_text_with_fallback
from backend.app.agents.nodes.career_agent import career_agent_node
from backend.app.agents.nodes.company_agent import company_agent_node
from backend.app.agents.nodes.interview_agent import interview_agent_node
from backend.app.agents.nodes.mcq_agent import mcq_agent_node
from backend.app.agents.nodes.resume_agent import resume_agent_node
from backend.app.agents.nodes.roadmap_agent import roadmap_agent_node
from backend.app.agents.prompts.agent_prompts import CHAT_SYSTEM
from backend.app.agents.prompts.common import language_instruction
from backend.app.agents.state import PrepPilotState


def chat_agent_node(state: PrepPilotState) -> PrepPilotState:
    lang = state.get("language", "bilingual")
    system = CHAT_SYSTEM.format(lang_rule=language_instruction(lang))
    reply = invoke_text_with_fallback(
        system_prompt=system,
        user_prompt=state.get("query") or "Hello!",
        multilingual=(lang in ("ta", "bilingual")),
        fast=(lang == "en"),
    )
    return {"response_text": reply, "structured_output": {"language": lang}}


def _route_intent(state: PrepPilotState) -> str:
    intent = state.get("intent") or "chat"
    valid = {"resume", "mcq", "roadmap", "company", "interview", "career", "chat"}
    return intent if intent in valid else "chat"


def build_preppilot_graph():
    workflow = StateGraph(PrepPilotState)
    workflow.add_node("resume", resume_agent_node)
    workflow.add_node("mcq", mcq_agent_node)
    workflow.add_node("roadmap", roadmap_agent_node)
    workflow.add_node("company", company_agent_node)
    workflow.add_node("interview", interview_agent_node)
    workflow.add_node("career", career_agent_node)
    workflow.add_node("chat", chat_agent_node)

    workflow.add_conditional_edges(
        START,
        _route_intent,
        {
            "resume": "resume",
            "mcq": "mcq",
            "roadmap": "roadmap",
            "company": "company",
            "interview": "interview",
            "career": "career",
            "chat": "chat",
        },
    )
    for node_name in ("resume", "mcq", "roadmap", "company", "interview", "career", "chat"):
        workflow.add_edge(node_name, END)

    return workflow.compile()


_GRAPH = None


def run_agent_graph(state: PrepPilotState) -> PrepPilotState:
    global _GRAPH
    if _GRAPH is None:
        _GRAPH = build_preppilot_graph()
    return _GRAPH.invoke(state)
