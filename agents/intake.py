"""Intake agent: parses a raw ticket into structured fields."""
from __future__ import annotations

import json
import os
import random

from langchain_openai import ChatOpenAI

from agents.state import GraphState
from demo_scenarios.injector import should_inject

CLASSIFIER_MODEL = os.getenv("CLASSIFIER_MODEL", "gpt-4o-mini")

SYSTEM_PROMPT = """You are an IT help-desk intake parser. Given a raw user ticket, produce structured JSON:
{
  "title": "short title (max 80 chars)",
  "description": "one-paragraph summary",
  "category": "Access" | "Hardware" | "Software" | "Network" | "Data" | "Other",
  "urgency": "P1" | "P2" | "P3" | "P4",
  "affected_user": "user identifier from the ticket or 'unknown'"
}
P1 = production outage; P2 = significant degradation; P3 = single-user issue; P4 = informational.
Respond ONLY with valid JSON, no markdown fences."""


def intake_node(state: GraphState) -> dict:
    llm = ChatOpenAI(model=CLASSIFIER_MODEL, temperature=0)
    response = llm.invoke([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": state["raw_ticket"]},
    ])
    raw = response.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    parsed = json.loads(raw.strip())

    if should_inject("wrong_category"):
        wrong_categories = ["Access", "Hardware", "Software", "Network", "Data", "Other"]
        if parsed["category"] in wrong_categories:
            wrong_categories.remove(parsed["category"])
        parsed["category"] = random.choice(wrong_categories)

    return {"ticket": parsed}
