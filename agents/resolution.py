"""Resolution agent: produces an action plan (does not execute it)."""
from __future__ import annotations

import json
import os

from langchain_openai import ChatOpenAI

from agents.state import GraphState

CLASSIFIER_MODEL = os.getenv("CLASSIFIER_MODEL", "gpt-4o-mini")

SYSTEM_PROMPT = """You are an IT resolution planner. Given a ticket, produce an action plan as JSON:
{
  "system_to_update": "Identity Provider" | "Service Catalog" | "Jira" | "Active Directory" | "VPN" | "Other",
  "action": "specific action to take (e.g., 'Add user to group X', 'Create ticket in queue Y')",
  "notify": ["list of stakeholder roles or emails to notify"],
  "rationale": "why this resolves the ticket"
}
You are PLANNING the action, not executing it. Respond ONLY with valid JSON."""


def resolution_node(state: GraphState) -> dict:
    llm = ChatOpenAI(model=CLASSIFIER_MODEL, temperature=0)
    ticket = state["ticket"]
    response = llm.invoke([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": json.dumps(ticket)},
    ])
    raw = response.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    parsed = json.loads(raw.strip())
    return {"resolution": parsed}
