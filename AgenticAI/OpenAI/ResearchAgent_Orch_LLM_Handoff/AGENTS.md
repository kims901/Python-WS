# Agent Instructions

## Project overview

Deep Research is a Python 3.12+ Gradio application. A research request runs through an OpenAI Agents SDK manager that calls planner, web search, and report writer tools, then hands the result to a notification agent. Tavily and Pushover are launched as stdio MCP servers. The app streams trace updates and the completed Markdown report to the browser and can export the report to PDF.

## Repository map

- `src/app.py` — Gradio UI, request lifecycle, browser state, cancel/trace controls, and PDF download wiring.
- `src/research_manager.py` — agent orchestration, MCP server lifetimes, and streamed progress.
- `src/research_agents/` — planner, search, writer, manager, and notification agent definitions.
- `src/mcp_servers/` — Tavily and Pushover MCP server configuration.
- `src/tracing/log_tracer.py` — in-memory OpenAI trace collection and HTML timeline rendering.
- `src/pdf_export.py` — Markdown-to-ReportLab PDF conversion.
- `src/ui_assets.py` — Gradio header HTML, CSS, browser JavaScript, and example queries.
- `docs/deployment.md` — Render and Hugging Face Spaces deployment and environment configuration.
- `Dockerfile` — container image (Python 3.12 + Node.js 22) for local or other container hosts. Hugging Face Spaces use the Gradio SDK; the `README.md` YAML header is the Space config.
- `docs/linkedin-post.md` — LinkedIn announcement; diagrams and screenshot live in `docs/images/`.

## Development workflow

- Use Python 3.12 or newer. The project uses `uv` and has a `uv.lock` lockfile.
- Install the project dependencies with `uv sync`. The app can be started with `uv run python src/app.py`.
- Tavily and Pushover servers are started through `npx`; Node.js/npm must be available at runtime.
- Configure `OPENAI_API_KEY`, `TAVILY_API_KEY`, `PUSHOVER_TOKEN`, and `PUSHOVER_USER` in the environment or local `.env` (template: `.env.example`). Optional settings are `DEFAULT_MODEL_NAME` and `HOW_MANY_SEARCHES`. Never commit secrets.
- `pyproject.toml` defines the runtime dependencies; `requirements.txt` lists the same packages for local pip installs, and `src/requirements.txt` is the copy Render builds from (its Root Directory is `src/`). Keep them in sync and run `uv lock` after changing `pyproject.toml`. The one intended difference: the root `requirements.txt` also lists `nodejs-wheel`, which supplies Node.js 22+ on the Hugging Face Gradio Space. Keep the README `sdk_version` in step with the Gradio version in `uv.lock`.
- The Tavily and Pushover MCP packages are pinned to specific npm versions in `src/mcp_servers/`. Upgrade them deliberately and test a full run.
- There is currently no dedicated test suite or configured lint command. For changes, prefer focused validation of the affected behavior and report clearly which checks were run. Do not invent test commands.

## Architecture and behavior

- Keep the orchestration flow in `ResearchManager.run`; agent prompts and structured output schemas belong in `src/research_agents/`.
- The Notification agent is a handoff, so the run's `final_output` is the notification confirmation, not the report. The report shown to the user is captured from `writer_tool` through its `custom_output_extractor`.
- Planner output is represented by `WebSearchPlan`/`WebSearchItem`; report output is represented by `ReportData`. Preserve these schemas and the manager's tool/handoff wiring when changing the workflow.
- MCP servers are context-managed inside the research task. Keep their lifetime around all agent calls that use them, and pass credentials through the server environment.
- Trace data is process-local and held in memory. `LogTracer.on_trace_start` clears finished traces whenever a new run starts and keeps in-progress ones. The browser persists the report and trace ID, but trace spans are not durable across new runs or server restarts.
- The UI generator's yielded tuple positions must continue to match `run_outputs` in `src/app.py`. Update both together when changing streamed UI state.
- PDF generation supports common Markdown constructs, not the full Markdown specification. Preserve HTML escaping and URL-scheme checks in `src/pdf_export.py` when extending formatting support.
- `src/ui_assets.py` contains a large embedded CSS/JavaScript UI surface. Keep browser selectors and Gradio element IDs synchronized with `src/app.py`.

## Change conventions

- Keep changes scoped to the relevant module and follow the existing Python style and type annotations where present.
- Avoid logging or rendering API credentials, and HTML-escape dynamic trace labels before including them in HTML.
- Do not edit compiled `__pycache__` files or local `.env` values.
- Update `README.md` or `docs/deployment.md` when user-facing setup, configuration, or deployment behavior changes.
- When a behavior cannot be verified without live API credentials or external MCP services, state that limitation instead of implying it was exercised.
