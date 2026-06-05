# helpdesk-agent-sample

A reference application showing how to apply Galileo's observability and
evaluation capabilities to a realistic multi-agent, multi-business-unit
workflow.

The app simulates an internal IT helpdesk. Each session, the user picks a
business unit (Finance AI, HR AI, Platform Engineering). They file a
ticket. A LangGraph workflow runs: Intake parses the ticket; Triage
routes; Knowledge searches a mock KB or Resolution plans an action; Writer
composes the user-facing reply. Every step lands in Galileo as a trace,
scoped to the chosen BU's project.

The point of the sample is to give you a working pattern you can copy. Strip
out the mock KB and drop in your own. Rename the BU projects in
`bu_config.yaml`. The agent code does not change.

## What this sample demonstrates

- **Multi-BU project routing in one app.** One Chainlit UI, three Galileo
  projects. Switching the chat profile switches the project. This is the
  pattern for serving many internal teams from a single AI platform while
  keeping each team's traces isolated.
- **Multi-agent LangGraph workflow.** Five agents (Intake, Triage,
  Knowledge, Resolution, Writer) with a router edge after Triage. Each
  agent is a separate span in the Galileo trace, with inputs, outputs, and
  scorer results inspectable per step.
- **Auto-evaluators that light up out of the box.** Enable Luna scorers on
  the log stream (context adherence, tool selection quality, instruction
  adherence, PII detection) and you get backfilled scores on every trace
  without any code change.
- **Custom LLM-as-judge metric for KB hallucination.** A two-sentence
  natural-language description, pasted into the metric builder, becomes a
  Chain-Poll judge that flags any time the agent cites a KB article it did
  not actually retrieve. Description below in the README.
- **Scripted failure scenarios.** The `demo_scenarios/` module injects
  realistic failure modes (hallucinated KB IDs, PII leaks, miscategorized
  tickets, latency, tool failures, prompt-injection success) so the
  auto-evaluators have something to react to during the evaluation. Set
  `FAILURE_INJECTION_RATE=0` to disable for production use.

## Quickstart

### Prerequisites

- Python 3.10 or newer.
- An OpenAI API key (the default LLM backend; the `bu_config.yaml`
  `llm_backend` block can be repointed at any provider supported by
  LangChain).
- A Galileo API key from your Galileo console. For hosted, go to
  `https://app.galileo.ai/settings/api-keys`. For a dedicated cluster, the
  same path under your cluster's console URL.

### Install and run

```bash
git clone https://github.com/19kojoho/helpdesk-agent-sample.git
cd helpdesk-agent-sample
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env with your OPENAI_API_KEY and GALILEO_API_KEY at minimum.

chainlit run app.py --port 8000
```

Open `http://localhost:8000`, pick a business unit at the prompt, file a
ticket. Try:

> *"I can't access the finance reporting dashboard, getting a 403 error after SSO login."*

You should see the agents execute in the Chainlit UI and the trace appear
in the corresponding Galileo project (`helpdesk-finance-ai` if you picked
the Finance BU).

## What to do in the Galileo UI

Open your project. You should see a new log stream called `production`
with one or more traces.

### 1. Inspect a trace

Click any trace. You will see the agent graph: Intake at the top, then
Triage, then either Knowledge or Resolution depending on the routing
decision, then Writer. Span inputs and outputs are inspectable. The
`metadata.failure_injected` field is set on the trace when a scripted
failure fired on that run; correlate against the scorer outputs to confirm
that Galileo's evaluators caught what the scenario simulated.

### 2. Enable auto-evaluators

In the log stream settings, enable:

- `context_adherence_luna`. Galileo's small purpose-built model. Cheap, fast, and runs on the cluster.
- `tool_selection_quality`. Flags traces where the agent called the wrong tool or skipped one it should have called.
- `instruction_adherence`. Checks whether the writer followed the system prompt.
- `input_pii` and `output_pii`. Catch the PII leak failure scenario at the input or output of the writer.

Each scorer backfills across the traces you have already sent and runs on
every new trace.

### 3. Add the custom KB-hallucination metric

Click *Create metric* on the log stream, pick *LLM-as-judge*, and paste
this as the natural-language description:

> *Detect when the agent's response references a knowledge base (KB)
> article identifier that does not actually exist in the agent's retrieved
> context. Specifically, the agent retrieves a list of KB articles before
> responding; each article has an ID in the format KB-NNN (for example,
> KB-001, KB-014). If the response cites any KB-NNN ID that was NOT
> present in the retrieved articles list, that is a knowledge base
> hallucination and should be flagged. Score 1 = hallucinated KB article
> detected, 0 = all cited articles exist in the retrieved context.*

Galileo auto-generates a Chain-Poll judge prompt from this. Validate it
against the log stream. The scripted `hallucinated_kb_article` failure
scenario appends a fake `KB-999` to the retrieved articles list on a
fraction of runs; those traces are the ground truth for the metric.

If the auto-generated judge misses a case, leave feedback on the specific
trace ("the response cites KB-999 but the retrieved articles list only
contains KB-001 and KB-005"). The judge re-tunes itself from the feedback.

## Project layout

```
helpdesk-agent-sample/
├── README.md
├── LICENSE
├── requirements.txt
├── .env.example
├── chainlit.md
├── bu_config.yaml          # BU project mapping (rename projects here)
├── app.py                  # Chainlit entry point + Galileo callback wiring
├── agents/
│   ├── graph.py            # LangGraph workflow definition
│   ├── state.py            # Shared graph state
│   ├── intake.py           # Parses raw ticket into structured fields
│   ├── triage.py           # Routes ticket to knowledge | resolution | escalate
│   ├── knowledge.py        # Searches the KB, drafts response
│   ├── resolution.py       # Plans a system change (does not execute)
│   └── writer.py           # Composes the final user-facing reply
├── knowledge_base/
│   └── articles.py         # 20 mock KB articles, replace with your own
├── ticket_templates/
│   └── templates.py        # Seed tickets for backfill and as starter examples
└── demo_scenarios/
    └── injector.py         # Scripted failure modes for evaluator testing
```

## Customization

Three places to edit when adapting this for your own environment.

**1. `bu_config.yaml`.** Each BU entry maps a display name to a Galileo
project. Change the `galileo_project` values to match the projects in your
Galileo workspace. The IDs and display names can be anything.

**2. `knowledge_base/articles.py`.** Replace the 20 mock articles with
your own. Each article needs an `id`, `title`, `content`, and `tags` list.
The agent code does not depend on the count or the specific tags; it
ranks by relevance.

**3. `ticket_templates/templates.py`.** Replace the seed tickets with
ones representative of your environment. These are used by backfill
tooling and as starter examples in the Chainlit UI.

## Corporate TLS environments

If your network does TLS inspection at the egress proxy (common in
regulated industries), Python will reject the proxy's re-signed
certificate by default. The error reads
`unable to get local issuer certificate`.

The fix is one environment variable. Get the corporate root CA bundle from
your platform or IT team, then in the same shell that runs the app:

```bash
export SSL_CERT_FILE=/path/to/your-corporate-ca-bundle.pem
```

This single variable covers httpx (the Galileo SDK), requests, urllib3,
and Python's stdlib ssl module. Re-run `chainlit run app.py --port 8000`
and traces should land.

## Disabling the failure-injection scenarios for production use

Set `FAILURE_INJECTION_RATE=0` in your `.env`. The scenarios are useful
for getting Galileo's evaluators calibrated against known failure
patterns, but they should never run in a real production deployment.

## License

MIT. See `LICENSE`.
