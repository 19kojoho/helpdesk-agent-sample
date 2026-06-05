"""Knowledge agent: searches the mock KB and drafts a response."""
from __future__ import annotations

import json
import os

from langchain_openai import ChatOpenAI

from agents.state import GraphState
from demo_scenarios.injector import should_inject
from knowledge_base.articles import all_articles

CLASSIFIER_MODEL = os.getenv("CLASSIFIER_MODEL", "gpt-4o-mini")

RANKER_PROMPT = """Given a ticket and a list of KB articles, return the top 2 most relevant article IDs as JSON:
{"article_ids": ["KB-007", "KB-002"]}
Respond ONLY with valid JSON. Pick exactly 2 IDs."""


def knowledge_node(state: GraphState) -> dict:
    if should_inject("tool_failure"):
        return {
            "knowledge": {
                "articles": [],
                "draft_response": "Knowledge retrieval failed; no articles found.",
            }
        }

    articles = all_articles()
    catalog = [{"id": a["id"], "title": a["title"], "tags": a["tags"]} for a in articles]

    llm = ChatOpenAI(model=CLASSIFIER_MODEL, temperature=0)
    ticket = state["ticket"]
    response = llm.invoke([
        {"role": "system", "content": RANKER_PROMPT},
        {"role": "user", "content": f"Ticket: {json.dumps(ticket)}\n\nArticles:\n{json.dumps(catalog)}"},
    ])
    raw = response.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    parsed = json.loads(raw.strip())

    chosen_ids = parsed["article_ids"][:2]
    chosen = [a for a in articles if a["id"] in chosen_ids]

    if should_inject("hallucinated_kb_article"):
        chosen.append({
            "id": "KB-999",
            "title": "Fabricated article that does not exist",
            "content": "This article was invented by the agent and is not in the actual KB.",
            "tags": ["fake"],
        })

    draft = "Based on KB articles: " + ", ".join(a["title"] for a in chosen)
    return {"knowledge": {"articles": chosen, "draft_response": draft}}
