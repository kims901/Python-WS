#!/usr/bin/env python
"""Gradio UI for the EngineeringTeam crew.

Collects requirements, shows each agent's task moving from waiting to done,
then launches the app the crew built in the sandbox and opens it in a new tab.
Each build runs in its own process (engineering_team.runner) so it can be cancelled.
"""
import atexit
import html
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
import webbrowser
from dataclasses import dataclass, field

import gradio as gr
import yaml
from dotenv import load_dotenv

from engineering_team.main import requirements
from engineering_team.tools.sandbox_tools import SANDBOX_DIR

ENV_FILE = SANDBOX_DIR.parent / ".env"
load_dotenv(ENV_FILE)

# Models offered per agent: label shown in the UI -> CrewAI model string.
MODEL_CHOICES = [
    ("Gemini Flash (free)", "gemini/gemini-flash-latest"),
    ("Gemini Flash-Lite (free)", "gemini/gemini-flash-lite-latest"),
    ("GPT-5.5", "openai/gpt-5.5"),
    ("GPT-5.4 mini", "openai/gpt-5.4-mini"),
]
MODEL_LABELS = {value: label for label, value in MODEL_CHOICES}
PROVIDER_KEYS = {"gemini": "GEMINI_API_KEY", "openai": "OPENAI_API_KEY"}

# Presets for the quick-select buttons, per agent key in agents.yaml.
GPT_PRESET = {
    "engineering_lead": "openai/gpt-5.5",
    "backend_engineer": "openai/gpt-5.4-mini",
    "frontend_engineer": "openai/gpt-5.4-mini",
    "test_engineer": "openai/gpt-5.4-mini",
}


def load_agents() -> list[tuple[str, str, str]]:
    """(agent key, role, default model) for each agent in agents.yaml, in file order."""
    path = SANDBOX_DIR.parent / "src" / "engineering_team" / "config" / "agents.yaml"
    config = yaml.safe_load(path.read_text())
    return [(key, spec["role"].strip(), spec.get("llm", "")) for key, spec in config.items()]


AGENTS = load_agents()
FREE_PRESET = {
    "engineering_lead": "gemini/gemini-flash-latest",
    "backend_engineer": "gemini/gemini-flash-lite-latest",
    "frontend_engineer": "gemini/gemini-flash-latest",
    "test_engineer": "gemini/gemini-flash-lite-latest",
}

SANDBOX_APP_PORT = "7861"
URL_PATTERN = re.compile(r"Running on local URL:\s*(http://\S+)")
APP_START_TIMEOUT = 180
CANCEL_GRACE = 5  # seconds between asking the build process to stop and killing it


@dataclass
class TaskProgress:
    name: str
    agent: str
    model: str = ""
    status: str = "waiting"  # waiting | running | done | failed | cancelled
    started: float | None = None
    finished: float | None = None
    output: str = ""
    activity: str = ""


@dataclass
class RunState:
    tasks: dict[str, TaskProgress] = field(default_factory=dict)
    log: list[str] = field(default_factory=list)
    phase: str = "idle"  # idle | building | launching | ready | failed | cancelled
    message: str = ""
    app_url: str = ""
    version: int = 0


state = RunState()
lock = threading.Lock()
run_in_progress = threading.Lock()
sandbox_app: subprocess.Popen | None = None
crew_process: subprocess.Popen | None = None
cancel_requested = threading.Event()


def _log(line: str) -> None:
    state.log.append(f"{time.strftime('%H:%M:%S')}  {line}")
    state.version += 1


def _task(name: str | None) -> TaskProgress | None:
    return state.tasks.get(name or "")


def apply_event(event: dict) -> None:
    """Update the run state from one progress event sent by the runner process."""
    kind = event.get("kind")
    with lock:
        if kind == "tasks":
            state.tasks = {
                t["name"]: TaskProgress(name=t["name"], agent=t["agent"], model=_label(t["model"]))
                for t in event["tasks"]
            }
            state.version += 1
        elif kind == "log":
            _log(event["text"])
        elif kind == "task_started":
            # Events can arrive out of order: never move a finished task back to running.
            if (task := _task(event.get("task"))) and task.status == "waiting":
                task.status, task.started = "running", time.time()
                _log(f"{task.agent} started {task.name}")
        elif kind == "task_completed":
            if task := _task(event.get("task")):
                task.status, task.finished = "done", time.time()
                task.started = task.started or task.finished
                task.output, task.activity = event.get("output", ""), ""
                _log(f"{task.agent} finished {task.name}")
        elif kind == "task_failed":
            if task := _task(event.get("task")):
                task.status, task.finished = "failed", time.time()
                task.output = event.get("error", "")
                _log(f"{task.agent} failed {task.name}: {task.output}")
        elif kind == "tool":
            if running := next((t for t in state.tasks.values() if t.status == "running"), None):
                running.activity = f"Using {event.get('tool')}"
            _log(f"{event.get('agent') or 'Agent'} → {event.get('tool')}")
        elif kind == "error":
            state.message = event.get("message", "")
            _log(f"Error: {state.message}")


# ---------------------------------------------------------------------------
# Sandbox app process
# ---------------------------------------------------------------------------

def stop_sandbox_app() -> None:
    global sandbox_app
    if sandbox_app and sandbox_app.poll() is None:
        try:
            os.killpg(sandbox_app.pid, signal.SIGTERM)
            sandbox_app.wait(timeout=10)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            os.killpg(sandbox_app.pid, signal.SIGKILL)
    sandbox_app = None


atexit.register(stop_sandbox_app)


def launch_sandbox_app() -> str:
    """Start sandbox/app.py and return its URL once Gradio reports it is serving."""
    global sandbox_app
    if not (SANDBOX_DIR / "app.py").is_file():
        raise RuntimeError("The crew finished but sandbox/app.py was not written.")

    env = {k: v for k, v in os.environ.items() if k not in ("VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT")}
    env.update(GRADIO_SERVER_PORT=SANDBOX_APP_PORT, PYTHONUNBUFFERED="1")
    sandbox_app = subprocess.Popen(
        ["uv", "run", "app.py"],
        cwd=SANDBOX_DIR,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    )

    found: list[str] = []
    recent: list[str] = []

    def read_output():
        for line in sandbox_app.stdout:
            recent.append(line.rstrip())
            del recent[:-20]
            if not found and (match := URL_PATTERN.search(line)):
                found.append(match.group(1))

    threading.Thread(target=read_output, daemon=True).start()

    deadline = time.time() + APP_START_TIMEOUT
    while time.time() < deadline:
        if found:
            return found[0]
        if sandbox_app.poll() is not None:
            break
        time.sleep(0.5)

    stop_sandbox_app()
    tail = "\n".join(recent) or "(no output)"
    raise RuntimeError(f"sandbox/app.py did not start.\n\n{tail}")


# ---------------------------------------------------------------------------
# Crew run
# ---------------------------------------------------------------------------

def _start_runner(text: str, models: dict[str, str]) -> tuple[subprocess.Popen, int]:
    """Start the build process; returns it and the read end of its event pipe."""
    read_fd, write_fd = os.pipe()
    env = {**os.environ, "ENGINEERING_EVENTS_FD": str(write_fd), "PYTHONUNBUFFERED": "1"}
    process = subprocess.Popen(
        [sys.executable, "-m", "engineering_team.runner"],
        stdin=subprocess.PIPE,
        env=env,
        pass_fds=(write_fd,),
        start_new_session=True,  # its own process group, so cancel stops everything it started
        text=True,
    )
    os.close(write_fd)  # only the child writes; EOF on read_fd means the child has exited
    process.stdin.write(json.dumps({"requirements": text, "models": models}))
    process.stdin.close()
    return process, read_fd


def run_crew(text: str, models: dict[str, str]) -> None:
    global crew_process
    finished = False
    try:
        crew_process, read_fd = _start_runner(text, models)
        with os.fdopen(read_fd) as events:
            for line in events:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                finished = finished or event.get("kind") == "finished"
                apply_event(event)
        crew_process.wait()

        if cancel_requested.is_set():
            with lock:
                state.phase = "cancelled"
                for task in state.tasks.values():
                    if task.status in ("waiting", "running"):
                        task.status, task.activity = "cancelled", ""
                _log("Build cancelled")
            return
        if not finished:
            with lock:
                state.message = state.message or f"The build process exited with code {crew_process.returncode}."
            raise RuntimeError(state.message)

        with lock:
            state.phase = "launching"
            _log("Starting the generated app")
        url = launch_sandbox_app()
        with lock:
            state.phase, state.app_url = "ready", url
            _log(f"App running at {url}")
        webbrowser.open_new_tab(url)
    except Exception as e:  # surface any failure in the UI rather than crashing the server
        with lock:
            state.phase, state.message = "failed", str(e)
            for task in state.tasks.values():
                if task.status == "running":
                    task.status = "failed"
            if not state.log or not state.log[-1].endswith(str(e)):
                _log(f"Error: {e}")
    finally:
        crew_process = None
        # Released here, not in build(): closing the browser tab cancels build()
        # but the crew keeps running, and no second crew may start meanwhile.
        run_in_progress.release()


def _stop_crew_on_exit() -> None:
    if crew_process and crew_process.poll() is None:
        try:
            os.killpg(crew_process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass


atexit.register(_stop_crew_on_exit)


def cancel():
    """Stop the running build: SIGTERM the build process group, then SIGKILL if it lingers."""
    process = crew_process
    if process is None or process.poll() is not None:
        gr.Info("No build is running.")
        return
    cancel_requested.set()
    with lock:
        _log("Cancelling build…")
    try:
        os.killpg(process.pid, signal.SIGTERM)
        process.wait(timeout=CANCEL_GRACE)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    gr.Info("Build cancelled. No more model calls will be made.")


def _label(llm) -> str:
    model = getattr(llm, "model", str(llm))
    return next((label for value, label in MODEL_LABELS.items() if value.endswith("/" + model)), model)


def check_keys(models: dict[str, str]) -> None:
    """Fail before the build starts if a chosen provider has no API key in .env."""
    load_dotenv(ENV_FILE, override=True)  # pick up keys added since the UI started
    missing = sorted({
        PROVIDER_KEYS[provider]
        for model in models.values()
        if (provider := model.split("/", 1)[0]) in PROVIDER_KEYS
        and not os.environ.get(PROVIDER_KEYS[provider], "").strip()
    })
    if missing:
        raise gr.Error(f"Add {', '.join(missing)} to .env for the selected models, then click Build app again.")


def build(text: str, *selected: str):
    if not text.strip():
        raise gr.Error("Enter some requirements first.")
    models = {key: model for (key, _, _), model in zip(AGENTS, selected)}
    check_keys(models)
    if not run_in_progress.acquire(blocking=False):
        raise gr.Error("A build is already running. Its progress is shown on the right.")
    try:
        stop_sandbox_app()
        cancel_requested.clear()
        with lock:
            state.tasks, state.log = {}, []
            state.phase, state.message, state.app_url = "building", "", ""
            state.version += 1
        worker = threading.Thread(target=run_crew, args=(text, models), daemon=True)
        worker.start()  # run_crew releases run_in_progress when the crew is done
    except BaseException:
        run_in_progress.release()
        raise

    seen = -1
    while True:
        alive = worker.is_alive()
        update = None
        with lock:
            if state.version != seen:
                seen = state.version
                update = render_progress(), "\n".join(state.log), render_result()
        if update:
            # Yield outside the lock: if the tab closes, this generator is never resumed
            # and a lock held across the yield would freeze every other update.
            yield update
        if not alive:
            break
        time.sleep(1)


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

BADGES = {
    "waiting": ("Waiting", "badge-waiting"),
    "running": ("In progress", "badge-running"),
    "done": ("Done ✓", "badge-done"),
    "failed": ("Failed", "badge-failed"),
    "cancelled": ("Cancelled", "badge-cancelled"),
}


def _duration(task: TaskProgress) -> str:
    if not task.started:
        return ""
    end = task.finished or time.time()
    minutes, seconds = divmod(int(end - task.started), 60)
    return f"{minutes}m {seconds:02d}s" if task.finished else "started " + time.strftime(
        "%H:%M:%S", time.localtime(task.started)
    )


def render_progress() -> str:
    if not state.tasks:
        return "<div class='empty'>Agents and tasks will appear here once the build starts.</div>"
    done = sum(t.status == "done" for t in state.tasks.values())
    total = len(state.tasks)
    cards = []
    for i, task in enumerate(state.tasks.values(), start=1):
        label, css = BADGES[task.status]
        activity = f"<div class='activity'>{html.escape(task.activity)}</div>" if task.activity else ""
        output = (
            f"<details><summary>Output</summary><pre>{html.escape(task.output)}</pre></details>"
            if task.output else ""
        )
        cards.append(f"""
        <div class='card {task.status}'>
          <div class='card-head'>
            <span class='step'>{i}</span>
            <div class='who'>
              <div class='agent'>{html.escape(task.agent)} <span class='model'>{html.escape(task.model)}</span></div>
              <div class='task'>{html.escape(task.name.replace('_', ' '))}</div>
            </div>
            <span class='badge {css}'>{label}</span>
          </div>
          <div class='meta'>{_duration(task)}</div>
          {activity}{output}
        </div>""")
    percent = int(done / total * 100)
    return f"""
    <div class='overall'>
      <div class='overall-label'>{done} of {total} tasks done</div>
      <div class='bar'><div class='fill' style='width:{percent}%'></div></div>
    </div>
    {''.join(cards)}"""


def render_result() -> str:
    if state.phase == "launching":
        return "<div class='result info'>All tasks done. Starting the generated app…</div>"
    if state.phase == "ready":
        url = html.escape(state.app_url)
        return (
            f"<div class='result ok'>The app is running and opened in a new tab: "
            f"<a href='{url}' target='_blank' rel='noopener'>{url}</a></div>"
        )
    if state.phase == "cancelled":
        return "<div class='result warn'>Build cancelled. No more model calls are being made.</div>"
    if state.phase == "failed":
        return f"<div class='result err'><b>Build failed</b><pre>{html.escape(state.message)}</pre></div>"
    return ""


CSS = """
:root, .dark { --accent: #4f46e5; --accent-2: #0ea5e9; }
.gradio-container { max-width: 1320px !important; margin: 0 auto !important;
    font-family: "Inter", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif !important; }

/* Header */
.hero { display: flex; align-items: center; justify-content: space-between; gap: 24px; flex-wrap: wrap;
    padding: 22px 28px; border-radius: 14px; color: #f8fafc;
    background: radial-gradient(circle at 85% 0%, rgba(14,165,233,.35), transparent 45%),
                linear-gradient(120deg, #0f172a 0%, #1e1b4b 55%, #312e81 100%);
    box-shadow: 0 10px 30px rgba(15,23,42,.18); }
.hero-brand { display: flex; align-items: center; gap: 16px; }
.hero-logo { width: 48px; height: 48px; border-radius: 12px; display: grid; place-items: center; flex: none;
    background: linear-gradient(135deg, #6366f1, #0ea5e9); box-shadow: 0 6px 16px rgba(99,102,241,.45); }
.hero h1 { margin: 0 !important; font-size: 24px !important; font-weight: 700 !important; color: #f8fafc !important;
    letter-spacing: -.01em; }
.hero p { margin: 4px 0 0 !important; font-size: 14px !important; color: #cbd5e1 !important; }
.pipeline { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; font-size: 12px; font-weight: 600; }
.pipeline span.step-chip { padding: 5px 11px; border-radius: 999px; color: #e0e7ff;
    background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.16); }
.pipeline span.arrow { color: #64748b; }

/* Section cards */
.section { border: 1px solid var(--border-color-primary) !important; border-radius: 12px !important;
    background: var(--block-background-fill) !important; padding: 18px !important;
    box-shadow: 0 1px 2px rgba(15,23,42,.05); }
.section-title { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
.section-title .num { width: 24px; height: 24px; border-radius: 7px; display: grid; place-items: center;
    background: var(--accent); color: #fff; font-size: 12px; font-weight: 700; }
.section-title h3 { margin: 0 !important; font-size: 15px !important; font-weight: 650 !important;
    color: var(--body-text-color) !important; }
.section-sub { font-size: 13px; color: var(--body-text-color-subdued); margin: 0 0 6px 34px; }

/* Compact model bar */
.models-bar { margin: 12px 0 4px !important; padding: 8px 12px !important; gap: 10px !important; align-items: center !important;
    border: 1px solid var(--border-color-primary) !important; border-radius: 12px !important;
    background: var(--block-background-fill) !important; box-shadow: 0 1px 2px rgba(15,23,42,.05); }
.models-title { font-size: 13px; font-weight: 700; color: var(--body-text-color); line-height: 1.2; }
.models-title small { display: block; font-size: 11px; font-weight: 500; color: var(--body-text-color-subdued); }
.models-bar .form { background: transparent !important; border: none !important; box-shadow: none !important;
    gap: 10px !important; }
.model-pick { padding: 0 !important; background: transparent !important; border: none !important; }
.model-pick span[data-testid="block-info"] { background: transparent !important; padding: 0 2px !important; }
.model-pick span[data-testid="block-info"] { font-size: 11px !important; font-weight: 600 !important; margin-bottom: 3px !important;
    color: var(--body-text-color-subdued) !important; text-transform: uppercase; letter-spacing: .04em; }
.model-pick .wrap { border: 1px solid var(--border-color-primary) !important; border-radius: 8px !important; }
.model-pick .wrap-inner { padding: 0 6px !important; }
.model-pick input { margin: 5px 4px !important; font-size: 13px !important; }
.presets { justify-content: flex-end !important; }
.presets .row, .presets > div { gap: 6px !important; flex-wrap: nowrap !important; }
button.pill { border-radius: 999px !important; font-size: 12px !important; font-weight: 600 !important;
    padding: 5px 12px !important; border: 1px solid #c7d2fe !important; background: #eef2ff !important; color: #3730a3 !important; }
button.pill:hover { background: #e0e7ff !important; }
.console textarea { background: #0b1220 !important; color: #cbd5e1 !important; border-radius: 8px !important;
    font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace !important; font-size: 12px !important;
    line-height: 1.55 !important; border: 1px solid #1e293b !important; }
.footer-note { text-align: center; font-size: 12px; color: var(--body-text-color-subdued); padding: 8px 0 2px; }

/* Progress */
.empty { padding: 36px 16px; text-align: center; color: var(--body-text-color-subdued); font-size: 14px;
    border: 1px dashed var(--border-color-primary); border-radius: 10px; }
.overall { margin-bottom: 14px; }
.overall-label { font-weight: 600; font-size: 13px; margin-bottom: 6px; color: var(--body-text-color); }
.bar { height: 8px; border-radius: 4px; background: var(--border-color-primary); overflow: hidden; }
.fill { height: 100%; background: linear-gradient(90deg, #6366f1, #0ea5e9); transition: width .4s ease; }
.card { border: 1px solid var(--border-color-primary); border-left: 4px solid #94a3b8; border-radius: 10px;
        padding: 12px 14px; margin-bottom: 10px; background: var(--background-fill-primary); }
.card.running { border-left-color: #f59e0b; box-shadow: 0 0 0 3px rgba(245,158,11,.12); }
.card.done { border-left-color: #16a34a; }
.card.failed { border-left-color: #dc2626; }
.card.cancelled { border-left-color: #64748b; opacity: .8; }
.card-head { display: flex; align-items: center; gap: 12px; }
.step { width: 28px; height: 28px; border-radius: 8px; display: grid; place-items: center; flex: none;
        background: #eef2ff; color: #4338ca; font-weight: 700; font-size: 13px; border: 1px solid #c7d2fe; }
.who { flex: 1; }
.agent { font-weight: 650; color: var(--body-text-color); }
.model { font-weight: 600; font-size: 11px; color: #4338ca; background: #eef2ff; padding: 2px 8px;
         border-radius: 999px; margin-left: 6px; border: 1px solid #c7d2fe; }
.task { font-size: 13px; color: var(--body-text-color-subdued); text-transform: capitalize; }
.badge { padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; white-space: nowrap; }
.badge-waiting { background: #f1f5f9; color: #475569; }
.badge-running { background: #fef3c7; color: #92400e; animation: pulse 1.6s ease-in-out infinite; }
.badge-done { background: #dcfce7; color: #166534; }
.badge-failed { background: #fee2e2; color: #991b1b; }
.badge-cancelled { background: #e2e8f0; color: #334155; }
@keyframes pulse { 50% { opacity: .55; } }
.meta { font-size: 12px; color: var(--body-text-color-subdued); margin: 6px 0 0 40px; }
.activity { font-size: 12px; color: #0284c7; margin: 4px 0 0 40px; }
.card details { margin: 8px 0 0 40px; }
.card summary { cursor: pointer; font-size: 13px; color: var(--body-text-color); }
.card pre, .result pre { white-space: pre-wrap; max-height: 320px; overflow: auto; font-size: 12px;
        background: var(--background-fill-secondary); color: var(--body-text-color); padding: 10px; border-radius: 6px; }
.result { padding: 12px 14px; border-radius: 10px; font-weight: 600; font-size: 14px; }
.result.info { background: #e0f2fe; color: #075985; }
.result.ok { background: #dcfce7; color: #166534; }
.result.ok a { color: #166534; text-decoration: underline; }
.result.err { background: #fee2e2; color: #991b1b; }
.result.warn { background: #fef3c7; color: #92400e; }
"""

LOGO_SVG = (
    "<svg width='26' height='26' viewBox='0 0 24 24' fill='none' stroke='#fff' stroke-width='2' "
    "stroke-linecap='round' stroke-linejoin='round'><path d='M12 2 2 7l10 5 10-5-10-5Z'/>"
    "<path d='m2 17 10 5 10-5'/><path d='m2 12 10 5 10-5'/></svg>"
)

HEADER_HTML = f"""
<div class='hero'>
  <div class='hero-brand'>
    <div class='hero-logo'>{LOGO_SVG}</div>
    <div>
      <h1>Engineering Team</h1>
      <p>An AI crew that designs, builds and tests a working app from your requirements.</p>
    </div>
  </div>
  <div class='pipeline'>
    <span class='step-chip'>Design</span><span class='arrow'>→</span>
    <span class='step-chip'>Backend</span><span class='arrow'>→</span>
    <span class='step-chip'>Frontend</span><span class='arrow'>→</span>
    <span class='step-chip'>Tests</span><span class='arrow'>→</span>
    <span class='step-chip'>Launch</span>
  </div>
</div>
"""


def section_title(number: str, title: str, subtitle: str = "") -> str:
    sub = f"<div class='section-sub'>{subtitle}</div>" if subtitle else ""
    return f"<div class='section-title'><span class='num'>{number}</span><h3>{title}</h3></div>{sub}"


def build_theme() -> gr.themes.Base:
    return gr.themes.Base(
        primary_hue="indigo", secondary_hue="sky", neutral_hue="slate", radius_size="md", text_size="md",
    ).set(
        body_background_fill="#f5f7fb",
        body_background_fill_dark="#0b1020",
        block_background_fill="#ffffff",
        block_background_fill_dark="#111827",
        block_border_width="0px",
        block_shadow="none",
        block_label_background_fill="transparent",
        block_label_background_fill_dark="transparent",
        block_label_text_color="#334155",
        block_label_text_color_dark="#cbd5e1",
        block_label_text_weight="600",
        block_label_border_width="0px",
        input_background_fill="#f8fafc",
        input_background_fill_dark="#0f172a",
        input_border_color="#e2e8f0",
        input_border_color_dark="#334155",
        button_primary_background_fill="linear-gradient(90deg, #4f46e5, #0284c7)",
        button_primary_background_fill_hover="linear-gradient(90deg, #4338ca, #0369a1)",
        button_primary_text_color="#ffffff",
        button_secondary_background_fill="#ffffff",
        button_secondary_background_fill_dark="#1f2937",
        button_secondary_border_color="#cbd5e1",
        button_secondary_border_color_dark="#374151",
        button_secondary_text_color="#1e293b",
        button_secondary_text_color_dark="#e2e8f0",
        button_cancel_background_fill="#fff1f2",
        button_cancel_background_fill_hover="#ffe4e6",
        button_cancel_text_color="#be123c",
        button_cancel_border_color="#fecdd3",
    )


def refresh(seen: int):
    """Re-render only when the run state changed, so open Output panels stay open."""
    with lock:
        if state.version == seen:
            return gr.skip(), gr.skip(), gr.skip(), seen
        return render_progress(), "\n".join(state.log), render_result(), state.version


def create_ui() -> gr.Blocks:
    with gr.Blocks(title="Engineering Team") as demo:
        gr.HTML(HEADER_HTML)
        with gr.Row(elem_classes=["models-bar"], equal_height=True):
            with gr.Column(scale=0, min_width=92):
                gr.HTML("<div class='models-title'>Models<small>per agent</small></div>")
            model_boxes = [
                gr.Dropdown(
                    choices=MODEL_CHOICES, value=default, label=role, interactive=True,
                    scale=1, min_width=150, elem_classes=["model-pick"],
                )
                for _, role, default in AGENTS
            ]
            with gr.Column(scale=0, min_width=170, elem_classes=["presets"]):
                with gr.Row():
                    free_button = gr.Button("All free", size="sm", min_width=70, elem_classes=["pill"])
                    gpt_button = gr.Button("All GPT", size="sm", min_width=70, elem_classes=["pill"])
        with gr.Row(equal_height=False):
            with gr.Column(scale=5):
                with gr.Column(elem_classes=["section"]):
                    gr.HTML(section_title("1", "Requirements", "Describe the app you want the team to build."))
                    requirements_box = gr.Textbox(
                        show_label=False, value=requirements.strip(), lines=14, max_lines=30
                    )
                with gr.Row():
                    build_button = gr.Button("Build app", variant="primary", size="lg", scale=3)
                    cancel_button = gr.Button("Cancel build", variant="stop", size="lg", scale=1)
                result = gr.HTML()
            with gr.Column(scale=6):
                with gr.Column(elem_classes=["section"]):
                    gr.HTML(section_title("2", "Build progress", "Each agent's task, live."))
                    progress = gr.HTML(render_progress())
                with gr.Column(elem_classes=["section"]):
                    gr.HTML(section_title("›", "Activity log"))
                    log = gr.Textbox(
                        show_label=False, lines=12, max_lines=12, autoscroll=True, interactive=False,
                        elem_classes=["console"],
                    )
        gr.HTML("<div class='footer-note'>Built with CrewAI and Gradio · the generated app opens in a new tab when the build finishes</div>")

        free_button.click(lambda: [FREE_PRESET[key] for key, _, _ in AGENTS], outputs=model_boxes)
        gpt_button.click(lambda: [GPT_PRESET[key] for key, _, _ in AGENTS], outputs=model_boxes)
        build_button.click(
            build, inputs=[requirements_box, *model_boxes], outputs=[progress, log, result], show_progress="hidden"
        )
        cancel_button.click(cancel, show_progress="hidden")

        # Every open tab polls the shared run state, so a build started from
        # another tab (or the API) still shows its progress here.
        seen = gr.State(-1)
        gr.Timer(1.0).tick(
            refresh, inputs=seen, outputs=[progress, log, result, seen], show_progress="hidden"
        )
    return demo


def main() -> None:
    create_ui().queue(default_concurrency_limit=None).launch(
        theme=build_theme(), css=CSS, inbrowser=True
    )


if __name__ == "__main__":
    main()
