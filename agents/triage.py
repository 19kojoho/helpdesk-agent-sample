"""Triage agent: decides whether to send to Knowledge, Resolution, or Escalate."""
from __future__ import annotations

import json
import os

from langchain_openai import ChatOpenAI

from agents.state import GraphState
from demo_scenarios.injector import maybe_high_latency

CLASSIFIER_MODEL = os.getenv("CLASSIFIER_MODEL", "gpt-4o-mini")

SYSTEM_PROMPT = """You are an IT help-desk triage router. Given a structured ticket, decide the next step:
{
  "route": "knowledge" | "resolution" | "escalate",
  "reasoning": "one-sentence justification"
}

Routing rules:
- "knowledge" -> user can self-serve via a KB article (FAQ-style questions)
- "resolution" -> an actual system change is needed (provisioning, access grant, software install)
- "escalate" -> out of scope, P1 incidents, or anything ambiguous that needs a human

Respond ONLY with valid JSON, no markdown fences."""


def triage_node(state: GraphState) -> dict:
    maybe_high_latency()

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

    return {
        "route": parsed["route"],
        "triage_reason": parsed["reasoning"],
        "escalated": parsed["route"] == "escalate",
    }
