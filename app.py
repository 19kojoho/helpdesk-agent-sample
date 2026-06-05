"""Chainlit entry point: BU selector and chat UI wrapping the LangGraph workflow."""
from __future__ import annotations

import json
import os
import random
import uuid

import chainlit as cl
import yaml
from dotenv import load_dotenv

load_dotenv()

from galileo import GalileoLogger
from galileo.handlers.langchain import GalileoCallback

from agents.graph import build_graph
from demo_scenarios.injector import current_failure, select_failure_for_run

_config_name = os.environ.get("BU_CONFIG_FILE", "bu_config.yaml")
with open(os.path.join(os.path.dirname(__file__), _config_name)) as f:
    CONFIG = yaml.safe_load(f)
BUSINESS_UNITS = {bu["id"]: bu for bu in CONFIG["business_units"]}


@cl.set_chat_profiles
async def chat_profiles():
    return [
        cl.ChatProfile(
            name=bu["display_name"],
            markdown_description=f"**{bu['description']}**\n\nTraces route to project `{bu['galileo_project']}`",
            icon=None,
        )
        for bu in CONFIG["business_units"]
    ]


@cl.on_chat_start
async def on_chat_start():
    profile_name = cl.user_session.get("chat_profile")
    bu = next((b for b in CONFIG["business_units"] if b["display_name"] == profile_name), None)
    if bu is None:
        bu = CONFIG["business_units"][0]

    cl.user_session.set("bu", bu)
    cl.user_session.set("session_id", str(uuid.uuid4()))

    sample = "I can't access the finance reporting dashboard, getting a 403 error after SSO login."
    await cl.Message(
        content=(
            f"**You're filing tickets as a {bu['display_name']} user.**\n\n"
            f"Traces will appear in Galileo project `{bu['galileo_project']}`.\n\n"
            f"Try a ticket like:\n> *{sample}*"
        )
    ).send()


def _build_galileo_callback(bu: dict) -> tuple[GalileoCallback, GalileoLogger]:
    logger = GalileoLogger(project=bu["galileo_project"], log_stream=bu["log_stream"])
    cb = GalileoCallback(galileo_logger=logger, start_new_trace=True, flush_on_chain_end=True)
    return cb, logger


def _trace_link(bu: dict) -> str:
    base = os.getenv("GALILEO_CONSOLE_URL", "https://api.galileo.ai")
    web = base.replace("api.", "console.", 1) if base.startswith("https://api.") else base
    return f"{web.rstrip('/')}/project/{bu['galileo_project']}"


@cl.on_message
async def on_message(msg: cl.Message):
    bu = cl.user_session.get("bu") or CONFIG["business_units"][0]

    user_email = "demo.user@acme.corp"
    user_employee_id = "AC-29871"

    select_failure_for_run(msg.content)

    callback, logger = _build_galileo_callback(bu)

    initial_state = {
        "raw_ticket": msg.content,
        "user_email": user_email,
        "user_employee_id": user_employee_id,
        "bu_id": bu["id"],
        "escalated": False,
    }

    graph = build_graph()

    async with cl.Step(name="Helpdesk multi-agent workflow", type="run") as parent_step:
        parent_step.input = msg.content
        try:
            result = graph.invoke(
                initial_state,
                config={
                    "callbacks": [callback],
                    "metadata": {
                        "bu": bu["id"],
                        "session_id": cl.user_session.get("session_id"),
                        "failure_injected": current_failure() or "none",
                        "user_satisfaction": random.randint(1, 5),
                    },
                },
            )
        except Exception as exc:
            parent_step.output = f"Error: {exc}"
            await cl.Message(content=f"Agent workflow failed: {exc}").send()
            return

        parent_step.output = json.dumps({
            "category": result.get("ticket", {}).get("category"),
            "urgency": result.get("ticket", {}).get("urgency"),
            "route": result.get("route"),
            "escalated": result.get("escalated", False),
            "failure_injected": current_failure() or "none",
        }, indent=2)

    async with cl.Step(name="Parsed ticket", type="tool") as ticket_step:
        ticket_step.output = json.dumps(result.get("ticket", {}), indent=2)

    final = result.get("final_response", "(no response generated)")
    await cl.Message(content=final).send()

    await cl.Message(
        content=f"[View trace in Galileo]({_trace_link(bu)})",
        author="system",
    ).send()
