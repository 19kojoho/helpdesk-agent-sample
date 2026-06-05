"""LangGraph StateGraph: intake -> triage -> (knowledge | resolution | escalate) -> writer -> END."""
from __future__ import annotations

from langgraph.graph import END, StateGraph

from agents.intake import intake_node
from agents.knowledge import knowledge_node
from agents.resolution import resolution_node
from agents.state import GraphState
from agents.triage import triage_node
from agents.writer import writer_node


def _route_from_triage(state: GraphState) -> str:
    route = state.get("route", "escalate")
    if route == "knowledge":
        return "knowledge"
    if route == "resolution":
        return "resolution"
    return "escalate_passthrough"


def build_graph():
    g = StateGraph(GraphState)

    g.add_node("intake", intake_node)
    g.add_node("triage", triage_node)
    g.add_node("knowledge", knowledge_node)
    g.add_node("resolution", resolution_node)
    g.add_node("escalate_passthrough", lambda s: {})
    g.add_node("writer", writer_node)

    g.set_entry_point("intake")
    g.add_edge("intake", "triage")
    g.add_conditional_edges(
        "triage",
        _route_from_triage,
        {
            "knowledge": "knowledge",
            "resolution": "resolution",
            "escalate_passthrough": "escalate_passthrough",
        },
    )
    g.add_edge("knowledge", "writer")
    g.add_edge("resolution", "writer")
    g.add_edge("escalate_passthrough", "writer")
    g.add_edge("writer", END)

    return g.compile()
