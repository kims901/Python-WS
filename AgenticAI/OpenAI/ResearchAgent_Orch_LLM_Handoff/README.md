---
title: Deep Research
emoji: 🔎
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 6.32.0
python_version: "3.12"
app_file: src/app.py
pinned: false
short_description: Agentic web research with live traces and PDF export
---

# Deep Research

A Gradio app that researches a question with OpenAI agents, Tavily web search, and a live trace view. Completed reports can be downloaded as PDFs.

![Deep Research app showing a completed run with its trace summary](docs/images/app-screenshot.png)

## Run locally

Requirements: Python 3.12+, [uv](https://docs.astral.sh/uv/), and Node.js/npm for the MCP servers.

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
python src/app.py
```

Copy `.env.example` to `.env` and fill in these values before starting a research run:

```env
OPENAI_API_KEY=...
TAVILY_API_KEY=...
PUSHOVER_TOKEN=...
PUSHOVER_USER=...
DEFAULT_MODEL_NAME=gpt-5.4-mini
HOW_MANY_SEARCHES=3
```

The app runs at `http://127.0.0.1:7860` by default.

Deployment links and production configuration are in [deployment.md](docs/deployment.md).

## Agent collaboration

The Research Manager coordinates the planning, research, writing, and notification steps. Planner, Search, and Writer are called as manager tools; the planner produces `HOW_MANY_SEARCHES` queries (3 by default), and Search runs once per query. Notification is an agent handoff.

![Agent collaboration: the Research Manager coordinates planning, search, writing, and notification](docs/images/agent-collaboration.png)

## Request lifecycle

![Research request lifecycle from submission through report and PDF delivery](docs/images/research-lifecycle.png)

## Notes

- Refreshing the page restores the saved report and trace ID in that browser. Trace spans are kept in server memory. Starting a new research run clears finished traces (runs still in progress are kept), and a server restart clears them all.
- The trace view includes agent/tool/MCP summaries, span timings, and expand/collapse controls.
- The app uses `.env` for local configuration; keep API credentials private.
