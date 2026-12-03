# Agent Instructions

## Project overview

Deep Research is a Python 3.12+ Gradio application. A research request runs through an OpenAI Agents SDK manager that calls planner, web search, and report writer tools, then hands the result to a notification agent. Tavily and Pushover are launched as stdio MCP servers. The app streams trace updates and the completed Markdown report to the browser and can export the report to PDF.

## Repository map

- `src/app.py` — Gradio UI, request lifecycle, browser state, cancel/trace controls, and PDF download wiring.
- `src/research_manager.py` — agent orchestration, MCP server lifetimes, and streamed progress.
- `src/aiagents/` — planner, search, writer, manager, and notification agent definitions.
- `src/aimcp/` — Tavily and Pushover MCP server configuration.
- `src/tracer/` — in-memory OpenAI trace collection and HTML timeline rendering. `database.py` contains a separate SQLite helper and is not used by the active request path.
- `src/pdf_export.py` — Markdown-to-ReportLab PDF conversion.
- `src/styles.py` — Gradio HTML, CSS, and browser JavaScript.
- `deployment.md` — Render links and deployment environment configuration.

## Development workflow

- Use Python 3.12 or newer. The project uses `uv` and has a `uv.lock` lockfile.
- Install the project dependencies with `uv sync`. The app can be started with `uv run python src/app.py`.
- Tavily and Pushover servers are started through `npx`; Node.js/npm must be available at runtime.
- Configure `OPENAI_API_KEY`, `TAVILY_API_KEY`, `PUSHOVER_TOKEN`, and `PUSHOVER_USER` in the environment or local `.env`. Optional settings are `DEFAULT_MODEL_NAME` and `HOW_MANY_SEARCHES`. Never commit secrets.
- `pyproject.toml` is the full project dependency definition; the root `requirements.txt` is a smaller deployment/runtime list. Keep dependency changes consistent with the intended install path and update `uv.lock` when changing `pyproject.toml` dependencies.
- There is currently no dedicated test suite or configured lint command. For changes, prefer focused validation of the affected behavior and report clearly which checks were run. Do not invent test commands.

## Architecture and behavior

- Keep the orchestration flow in `ResearchManager.run`; agent prompts and structured output schemas belong in `src/aiagents/`.
- Planner output is represented by `WebSearchPlan`/`WebSearchItem`; report output is represented by `ReportData`. Preserve these schemas and the manager's tool/handoff wiring when changing the workflow.
- MCP servers are context-managed inside the research task. Keep their lifetime around all agent calls that use them, and pass credentials through the server environment.
- Trace data is process-local and held in memory. The browser persists the report and trace ID, but trace spans are not durable across server restarts.
- The UI generator's yielded tuple positions must continue to match `run_outputs` in `src/app.py`. Update both together when changing streamed UI state.
- PDF generation supports common Markdown constructs, not the full Markdown specification. Preserve HTML escaping and URL-scheme checks in `src/pdf_export.py` when extending formatting support.
- `src/styles.py` contains a large embedded CSS/JavaScript UI surface. Keep browser selectors and Gradio element IDs synchronized with `src/app.py`.

## Change conventions

- Keep changes scoped to the relevant module and follow the existing Python style and type annotations where present.
- Avoid logging or rendering API credentials, and HTML-escape dynamic trace labels before including them in HTML.
- Do not edit compiled `__pycache__` files or local `.env` values.
- Update `README.md` or `deployment.md` when user-facing setup, configuration, or deployment behavior changes.
- When a behavior cannot be verified without live API credentials or external MCP services, state that limitation instead of implying it was exercised.
