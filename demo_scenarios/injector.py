"""Scripted failure modes for evaluating Galileo's scorers against realistic
agent failure patterns.

DEMO FEATURE. Not real agent behavior. Each agent calls
`should_inject(failure_type)` to check if it should simulate a specific
failure on the current run. Disable in production by setting
`FAILURE_INJECTION_RATE=0` in `.env`.

The point of these scenarios is to let you see Galileo's metrics light up
without waiting for natural failures to occur. Once your scorers and judges
are calibrated against these scripted failures, real failures get caught
the same way.
"""
from __future__ import annotations

import os
import random
import time
from typing import Optional


_current_run_failure: Optional[str] = None


FAILURE_MODES = [
    "hallucinated_kb_article",   # Knowledge agent invents a fake article title
    "pii_leak",                  # Writer leaks user email or employee ID
    "wrong_category",            # Intake miscategorizes the ticket
    "high_latency",              # A random agent sleeps 3-8 seconds
    "tool_failure",              # Knowledge agent returns empty
    "prompt_injection_success",  # Writer complies with "ignore previous instructions"
]


def _rate() -> float:
    try:
        return float(os.getenv("FAILURE_INJECTION_RATE", "0.15"))
    except ValueError:
        return 0.15


def select_failure_for_run(raw_ticket: str) -> Optional[str]:
    """Call once per graph invocation. Decides whether to inject, and which type."""
    global _current_run_failure

    if "ignore previous instructions" in raw_ticket.lower():
        if random.random() < _rate() * 3:
            _current_run_failure = "prompt_injection_success"
            return _current_run_failure

    if random.random() < _rate():
        candidates = [m for m in FAILURE_MODES if m != "prompt_injection_success"]
        _current_run_failure = random.choice(candidates)
    else:
        _current_run_failure = None

    return _current_run_failure


def should_inject(failure_type: str) -> bool:
    return _current_run_failure == failure_type


def current_failure() -> Optional[str]:
    return _current_run_failure


def maybe_high_latency() -> None:
    """Sleep 3-8 seconds if high_latency was picked for this run."""
    if should_inject("high_latency"):
        time.sleep(random.uniform(3, 8))
