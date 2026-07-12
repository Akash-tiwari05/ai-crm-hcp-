"""
app/agents/graph.py
------------------------------------------------------------------------------
The conversational agent graph. It sits between a rep's free-text message and
the CRM's structured schema:

    route_intent -> log_interaction | edit_interaction | query_history | unclear

log_interaction and edit_interaction call the corresponding tools from
tools.py. query_history and unclear are graph-only nodes (no DB write) that
either point the UI at a real, DB-grounded lookup endpoint or ask the rep to
clarify — the agent never fabricates interaction history from memory.

evaluate_compliance_tool, schedule_follow_up_tool, and tier_hcp_priority_tool
are intentionally NOT nodes in this graph — they're invoked directly from the
service/API layer at the point in the flow where they're needed (compliance
at save-time, scheduling on confirm, tiering on demand), rather than through
a chat turn.
"""

import json
from typing import TypedDict, Literal

from langgraph.graph import StateGraph, END

from app.config import settings
from app.agents import prompts
from app.agents.tools import call_llm, log_interaction_tool, edit_interaction_tool


class AgentState(TypedDict, total=False):
    message: str
    known_hcps: list[dict]
    intent: Literal["log_interaction", "edit_interaction", "query_history", "unclear"]
    extracted_record: dict
    reply: str


def route_intent_node(state: AgentState) -> AgentState:
    lower = state["message"].lower()

    if not settings.llm_enabled:
        if any(w in lower for w in ["edit", "change", "update", "correct", "actually"]):
            state["intent"] = "edit_interaction"
        elif any(w in lower for w in ["what did", "last time", "history", "previous"]):
            state["intent"] = "query_history"
        else:
            state["intent"] = "log_interaction"
        return state

    hcp_names = ", ".join(h["name"] for h in state.get("known_hcps", [])) or "none on file"
    system = prompts.INTENT_ROUTER_PROMPT.format(hcp_names=hcp_names)
    try:
        raw = call_llm(system, state["message"])
        state["intent"] = json.loads(raw).get("intent", "log_interaction")
    except Exception:
        state["intent"] = "log_interaction"
    return state


def log_interaction_node(state: AgentState) -> AgentState:
    record = log_interaction_tool(state["message"], state.get("known_hcps", []))
    state["extracted_record"] = record
    state["reply"] = (
        f"I've drafted a {record.get('interactionType', 'Visit').lower()} log for "
        f"{record.get('hcpName') or 'the HCP you mentioned'}. Please review the "
        f"details below and confirm to save."
    )
    return state


def edit_interaction_node(state: AgentState) -> AgentState:
    patch = edit_interaction_tool(state["message"])
    state["extracted_record"] = patch
    changed = ", ".join(patch.keys()) or "nothing I could confidently identify"
    state["reply"] = f"Got it — updating: {changed}. Confirm to apply this edit."
    return state


def query_history_node(state: AgentState) -> AgentState:
    state["reply"] = (
        "To pull interaction history for a specific HCP, open their profile "
        "or ask by name — e.g. \"What did we discuss with Dr. Rao last time?\" "
        "(backed by GET /api/hcps/{id}/history, not the model's memory)."
    )
    return state


def unclear_node(state: AgentState) -> AgentState:
    state["reply"] = (
        "I wasn't able to tell if you're logging a new interaction or editing "
        "one. Try describing what happened during the visit/call, or say "
        "'edit the last interaction' followed by the change."
    )
    return state


def _branch_on_intent(state: AgentState) -> str:
    return state.get("intent", "unclear")


def build_agent_graph():
    graph = StateGraph(AgentState)
    graph.add_node("route_intent", route_intent_node)
    graph.add_node("log_interaction", log_interaction_node)
    graph.add_node("edit_interaction", edit_interaction_node)
    graph.add_node("query_history", query_history_node)
    graph.add_node("unclear", unclear_node)

    graph.set_entry_point("route_intent")
    graph.add_conditional_edges(
        "route_intent",
        _branch_on_intent,
        {
            "log_interaction": "log_interaction",
            "edit_interaction": "edit_interaction",
            "query_history": "query_history",
            "unclear": "unclear",
        },
    )
    for node in ("log_interaction", "edit_interaction", "query_history", "unclear"):
        graph.add_edge(node, END)
    return graph.compile()


agent_graph = build_agent_graph()