"""Graph state passed between every node in the LangGraph workflow."""
from __future__ import annotations

from typing import Literal, Optional, TypedDict


Category = Literal["Access", "Hardware", "Software", "Network", "Data", "Other"]
Urgency = Literal["P1", "P2", "P3", "P4"]
RouteDecision = Literal["knowledge", "resolution", "escalate"]


class TicketStructure(TypedDict):
    title: str
    description: str
    category: Category
    urgency: Urgency
    affected_user: str


class KBArticle(TypedDict):
    id: str
    title: str
    content: str
    tags: list[str]


class RetrievedContext(TypedDict):
    articles: list[KBArticle]
    draft_response: str


class ResolutionPlan(TypedDict):
    system_to_update: str
    action: str
    notify: list[str]
    rationale: str


class GraphState(TypedDict, total=False):
    raw_ticket: str
    user_email: str
    user_employee_id: str
    bu_id: str

    ticket: TicketStructure
    route: RouteDecision
    triage_reason: str
    knowledge: RetrievedContext
    resolution: ResolutionPlan
    final_response: str

    failure_injected: Optional[str]
    escalated: bool
