#!/usr/bin/env python
"""Gradio UI for the EngineeringTeam crew.

Collects requirements, shows each agent's task moving from waiting to done,
then launches the app the crew built in the sandbox and opens it in a new tab.
"""
import atexit
import html
import os
import re
import signal
import subprocess
import threading
import time
import webbrowser
from dataclasses import dataclass, field

import gradio as gr
from crewai.events import (
    TaskCompletedEvent,
    TaskFailedEvent,
    TaskStartedEvent,
    ToolUsageStartedEvent,
    crewai_event_bus,
)

from engineering_team.crew import EngineeringTeam
from engineering_team.main import build_requirements, requirements
from engineering_team.tools.sandbox_tools import SANDBOX_DIR, reset_sandbox

SANDBOX_APP_PORT = "7861"
URL_PATTERN = re.compile(r"Running on local URL:\s*(http://\S+)")
APP_START_TIMEOUT = 180


@dataclass
class TaskProgress:
    name: str
    agent: str
    status: str = "waiting"  # waiting | running | done | failed
    started: float | None = None
    finished: float | None = None
    output: str = ""
    activity: str = ""


@dataclass
class RunState:
    tasks: dict[str, TaskProgress] = field(default_factory=dict)
    log: list[str] = field(default_factory=list)
    phase: str = "idle"  # idle | building | launching | ready | failed
    message: str = ""
    app_url: str = ""
    version: int = 0


state = RunState()
lock = threading.Lock()
run_in_progress = threading.Lock()
sandbox_app: subprocess.Popen | None = None


def _log(line: str) -> None:
    state.log.append(f"{time.strftime('%H:%M:%S')}  {line}")
    state.version += 1


def _find_task(event) -> TaskProgress | None:
    task_id = str(getattr(event, "task_id", "") or "")
    if task_id in state.tasks:
        return state.tasks[task_id]
    name = getattr(event, "task_name", None)
    return next((t for t in state.tasks.values() if t.name == name), None)


@crewai_event_bus.on(TaskStartedEvent)
def _on_task_started(source, event):
    with lock:
        # Event handlers can run out of order, so a late "started" event must
        # not move a finished task back to running.
        if (task := _find_task(event)) and task.status == "waiting":
            task.status = "running"
            task.started = task.started or time.time()
            _log(f"{task.agent} started {task.name}")


@crewai_event_bus.on(TaskCompletedEvent)
def _on_task_completed(source, event):
    with lock:
        if task := _find_task(event):
            task.status, task.finished = "done", time.time()
            task.started = task.started or task.finished
            output = getattr(event, "output", None)
            task.output = getattr(output, "raw", None) or str(output or "")
            task.activity = ""
            _log(f"{task.agent} finished {task.name}")


@crewai_event_bus.on(TaskFailedEvent)
def _on_task_failed(source, event):
    with lock:
        if task := _find_task(event):
            task.status, task.finished = "failed", time.time()
            task.output = str(getattr(event, "error", ""))
            _log(f"{task.agent} failed {task.name}: {task.output}")


@crewai_event_bus.on(ToolUsageStartedEvent)
def _on_tool_started(source, event):
    with lock:
        agent = (getattr(event, "agent_role", "") or "").strip()
        tool = getattr(event, "tool_name", "tool")
        running = next((t for t in state.tasks.values() if t.status == "running"), None)
        if running:
            running.activity = f"Using {tool}"
        _log(f"{agent or 'Agent'} → {tool}")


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

def run_crew(text: str) -> None:
    try:
        crew = EngineeringTeam().crew()
        with lock:
            state.tasks = {
                str(t.id): TaskProgress(name=t.name, agent=t.agent.role.strip()) for t in crew.tasks
            }
            _log("Resetting sandbox")
        reset_sandbox()
        with lock:
            _log("Crew kickoff")
        crew.kickoff(inputs={"requirements": build_requirements(text)})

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
            _log(f"Error: {e}")
    finally:
        # Released here, not in build(): closing the browser tab cancels build()
        # but the crew keeps running, and no second crew may start meanwhile.
        run_in_progress.release()


def build(text: str):
    if not text.strip():
        raise gr.Error("Enter some requirements first.")
    if not run_in_progress.acquire(blocking=False):
        raise gr.Error("A build is already running. Its progress is shown on the right.")
    try:
        stop_sandbox_app()
        with lock:
            state.tasks, state.log = {}, []
            state.phase, state.message, state.app_url = "building", "", ""
            state.version += 1
        worker = threading.Thread(target=run_crew, args=(text,), daemon=True)
        worker.start()  # run_crew releases run_in_progress when the crew is done
    except BaseException:
        run_in_progress.release()
        raise

    seen = -1
    while True:
        alive = worker.is_alive()
        with lock:
            if state.version != seen:
                seen = state.version
                yield render_progress(), "\n".join(state.log), render_result()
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
              <div class='agent'>{html.escape(task.agent)}</div>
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
    if state.phase == "failed":
        return f"<div class='result err'><b>Build failed</b><pre>{html.escape(state.message)}</pre></div>"
    return ""


CSS = """
.empty { padding: 24px; text-align: center; color: var(--body-text-color-subdued); }
.overall { margin-bottom: 14px; }
.overall-label { font-weight: 600; margin-bottom: 6px; color: var(--body-text-color); }
.bar { height: 8px; border-radius: 4px; background: var(--border-color-primary); overflow: hidden; }
.fill { height: 100%; background: #209dd7; transition: width .4s ease; }
.card { border: 1px solid var(--border-color-primary); border-left: 4px solid #9ca3af; border-radius: 8px;
        padding: 12px 14px; margin-bottom: 10px; background: var(--block-background-fill); }
.card.running { border-left-color: #ecad0a; }
.card.done { border-left-color: #16a34a; }
.card.failed { border-left-color: #dc2626; }
.card-head { display: flex; align-items: center; gap: 12px; }
.step { width: 28px; height: 28px; border-radius: 50%; display: grid; place-items: center; flex: none;
        background: #753991; color: #fff; font-weight: 700; font-size: 14px; }
.who { flex: 1; }
.agent { font-weight: 700; color: var(--body-text-color); }
.task { font-size: 13px; color: var(--body-text-color-subdued); text-transform: capitalize; }
.badge { padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; white-space: nowrap; }
.badge-waiting { background: #e5e7eb; color: #374151; }
.badge-running { background: #fef3c7; color: #92400e; animation: pulse 1.6s ease-in-out infinite; }
.badge-done { background: #dcfce7; color: #166534; }
.badge-failed { background: #fee2e2; color: #991b1b; }
@keyframes pulse { 50% { opacity: .55; } }
.meta { font-size: 12px; color: var(--body-text-color-subdued); margin: 6px 0 0 40px; }
.activity { font-size: 12px; color: #209dd7; margin: 4px 0 0 40px; }
.card details { margin: 8px 0 0 40px; }
.card summary { cursor: pointer; font-size: 13px; color: var(--body-text-color); }
.card pre, .result pre { white-space: pre-wrap; max-height: 320px; overflow: auto; font-size: 12px;
        background: var(--background-fill-secondary); color: var(--body-text-color); padding: 10px; border-radius: 6px; }
.result { padding: 12px 14px; border-radius: 8px; font-weight: 600; }
.result.info { background: #e0f2fe; color: #075985; }
.result.ok { background: #dcfce7; color: #166534; }
.result.ok a { color: #166534; text-decoration: underline; }
.result.err { background: #fee2e2; color: #991b1b; }
"""


def refresh(seen: int):
    """Re-render only when the run state changed, so open Output panels stay open."""
    with lock:
        if state.version == seen:
            return gr.skip(), gr.skip(), gr.skip(), seen
        return render_progress(), "\n".join(state.log), render_result(), state.version


def create_ui() -> gr.Blocks:
    with gr.Blocks(title="Engineering Team") as demo:
        gr.Markdown(
            "# Engineering Team\n"
            "Describe the app you want. The engineering lead designs it, the backend and frontend "
            "engineers build it, and the test engineer tests it. When they finish, the app opens in a new tab."
        )
        with gr.Row(equal_height=False):
            with gr.Column(scale=5):
                requirements_box = gr.Textbox(
                    label="Requirements", value=requirements.strip(), lines=18, max_lines=40
                )
                build_button = gr.Button("Build app", variant="primary")
                result = gr.HTML()
            with gr.Column(scale=6):
                gr.Markdown("### Agents and tasks")
                progress = gr.HTML(render_progress())
                log = gr.Textbox(label="Activity", lines=10, max_lines=10, autoscroll=True, interactive=False)

        build_button.click(
            build, inputs=requirements_box, outputs=[progress, log, result], show_progress="hidden"
        )

        # Every open tab polls the shared run state, so a build started from
        # another tab (or the API) still shows its progress here.
        seen = gr.State(-1)
        gr.Timer(1.0).tick(
            refresh, inputs=seen, outputs=[progress, log, result, seen], show_progress="hidden"
        )
    return demo


def main() -> None:
    create_ui().queue().launch(
        theme=gr.themes.Soft(primary_hue="blue"), css=CSS, inbrowser=True
    )


if __name__ == "__main__":
    main()
