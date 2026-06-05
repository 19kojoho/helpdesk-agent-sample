# Internal IT helpdesk — multi-agent reference

A reference application showing Galileo's observability and evaluation
capabilities applied to a realistic multi-agent workflow.

## What this app does

Simulates an internal IT helpdesk where a user files a ticket and a
multi-agent LangGraph workflow resolves it. Each run produces a Galileo
trace showing the agent handoffs, retrieved KB articles, and final
response.

## How to use it

1. **Select a business unit** at session start. Each BU routes traces to
   its own Galileo project.
2. **File a ticket** by describing an IT issue in natural language.
3. **Watch the agents work**: Intake → Triage → Knowledge or Resolution → Writer.
4. **Open the trace link** to inspect the full execution and scores in Galileo.

## Try a sample ticket

> "I can't access the finance reporting dashboard, getting a 403 error after SSO login."

The Intake agent parses the ticket. The Triage agent routes it.
The Knowledge agent retrieves the relevant articles. The Writer agent
drafts the response.
