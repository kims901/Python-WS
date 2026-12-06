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

from engineering_team.requirements import requirements
from engineering_team.server import PREVIEW_PATH, is_hosted, serve
from engineering_team.model import FREE_PRESET, GPT_PRESET, MODEL_CHOICES, missing_keys, model_label
from engineering_team.styles import CSS, HEAD_JS, HEADER_HTML, build_theme, section_title
from engineering_team.tracing.log_tracer import end_span, finish_trace, make_trace_id, render_trace, start_span, start_trace
from engineering_team.tools.sandbox_tools import SANDBOX_DIR

ENV_FILE = SANDBOX_DIR.parent / ".env"
load_dotenv(ENV_FILE)

def load_agents() -> list[tuple[str, str, str]]:
    """(agent key, role, default model) for each agent in agents.yaml, in file order."""
    path = SANDBOX_DIR.parent / "src" / "engineering_team" / "config" / "agents.yaml"
    config = yaml.safe_load(path.read_text())
    return [(key, spec["role"].strip(), spec.get("llm", "")) for key, spec in config.items()]


AGENTS = load_agents()

SANDBOX_APP_PORT = "7861"
URL_PATTERN = re.compile(r"Running on local URL:\s*(http://\S+)")
APP_START_TIMEOUT = 180
CANCEL_GRACE = 5  # seconds between asking the build process to stop and killing it


@dataclass
class TaskProgress:
    name: str
    agent: str
    model: str = ""
    step: int = 0
    step_name: str = ""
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
    trace_id: str = ""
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
                t["name"]: TaskProgress(
                    name=t["name"], agent=t["agent"], model=model_label(t["model"]),
                    step=t.get("step", 0), step_name=t.get("step_name", ""),
                )
                for t in event["tasks"]
            }
            state.version += 1
        elif kind == "log":
            _log(event["text"])
        elif kind == "span_start":
            start_span(state.trace_id, event["id"], event.get("parent"), event["name"], event["span_kind"], event.get("at"))
            state.version += 1
        elif kind == "span_end":
            end_span(state.trace_id, event["id"], event.get("error", False), event.get("at"))
            state.version += 1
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
            # Several tasks can run at once, so credit the tool call to the running task of that agent.
            agent = event.get("agent")
            running = [t for t in state.tasks.values() if t.status == "running"]
            if task := next((t for t in running if t.agent == agent), running[0] if len(running) == 1 else None):
                task.activity = f"Using {event.get('tool')}"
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
    if is_hosted():
        # Served to the browser through the reverse proxy at PREVIEW_PATH (see server.py).
        env["GRADIO_ROOT_PATH"] = PREVIEW_PATH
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
            return PREVIEW_PATH + "/" if is_hosted() else found[0]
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
        with lock:
            finish_trace(state.trace_id)
            state.version += 1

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
        if not is_hosted():  # on a server there is no local browser; the UI shows the link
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
        with lock:
            finish_trace(state.trace_id)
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


def check_keys(models: dict[str, str]) -> None:
    """Fail before the build starts if a chosen provider has no API key in .env."""
    load_dotenv(ENV_FILE, override=True)  # pick up keys added since the UI started
    missing = missing_keys(models.values())
    if missing:
        where = "the service's environment variables" if is_hosted() else ".env"
        raise gr.Error(f"Add {', '.join(missing)} to {where} for the selected models, then click Build app again.")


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
            state.trace_id = make_trace_id()
            start_trace(state.trace_id, "Engineering Team build")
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
                update = render_progress(), render_trace(state.trace_id), render_log(), render_result()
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
    current_step = None
    for i, task in enumerate(state.tasks.values(), start=1):
        if task.step and task.step != current_step:
            current_step = task.step
            parallel = "<span class='parallel'>parallel</span>" if "parallel" in task.step_name else ""
            title = html.escape(task.step_name.split(" · ")[0])
            cards.append(f"<div class='step-head'>Step {task.step} · {title}{parallel}</div>")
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


def render_log() -> str:
    if not state.log:
        return "<div class='empty'>Build events will appear here once the build starts.</div>"
    rows = []
    for line in state.log:
        stamp, _, text = line.partition("  ")
        lowered = text.lower()
        tone = (" log-err" if "error" in lowered or "failed" in lowered
                else " log-ok" if "finished" in lowered or "running at" in lowered
                else " log-warn" if "cancel" in lowered else "")
        rows.append(f"<div class='log-row{tone}'><span class='log-time'>{html.escape(stamp)}</span>"
                    f"<span class='log-text'>{html.escape(text)}</span></div>")
    return f"<div class='log-list'>{''.join(rows)}</div>"


def render_result() -> str:
    if state.phase == "launching":
        return "<div class='result info'>All tasks done. Starting the generated app…</div>"
    if state.phase == "ready":
        url = html.escape(state.app_url)
        return (
            f"<div class='result ok'>The app is running{'' if is_hosted() else ' and opened in a new tab'}: "
            f"<a href='{url}' target='_blank' rel='noopener'>{url}</a></div>"
        )
    if state.phase == "cancelled":
        return "<div class='result warn'>Build cancelled. No more model calls are being made.</div>"
    if state.phase == "failed":
        return f"<div class='result err'><b>Build failed</b><pre>{html.escape(state.message)}</pre></div>"
    return ""


def refresh(seen: int):
    """Re-render only when the run state changed, so open Output panels stay open."""
    with lock:
        if state.version == seen:
            return gr.skip(), gr.skip(), gr.skip(), gr.skip(), seen
        return render_progress(), render_trace(state.trace_id), render_log(), render_result(), state.version


def button_states(seen: tuple | None):
    """Build is enabled only when no build runs; Cancel only while the build process runs.

    Updates only when the states change, so a click is never undone by a stale refresh.
    """
    process = crew_process
    current = (not run_in_progress.locked(), process is not None and process.poll() is None)
    if list(current) == list(seen or ()):
        return gr.skip(), gr.skip(), seen
    can_build, can_cancel = current
    return gr.update(interactive=can_build), gr.update(interactive=can_cancel), current


def requirement_stats(text: str) -> str:
    words = len(text.split())
    lines = len([line for line in text.splitlines() if line.strip()])
    hint = "Ready to build" if words >= 15 else "Add more detail for a better result"
    css = "ok" if words >= 15 else "low"
    return (f"<div class='req-footer'><span class='req-hint {css}'>{hint}</span>"
            f"<span>{lines} line{'' if lines == 1 else 's'} · {words} word{'' if words == 1 else 's'}</span></div>")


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
                    with gr.Group(elem_classes=["req-editor"]):
                        with gr.Row(elem_classes=["req-toolbar"], equal_height=True):
                            gr.HTML("<div class='req-label'>Specification</div>")
                            example_button = gr.Button("Load example", size="sm", scale=0, min_width=0, elem_classes=["req-tool"])
                            clear_button = gr.Button("Clear", size="sm", scale=0, min_width=0, elem_classes=["req-tool"])
                        requirements_box = gr.Textbox(
                            show_label=False, value=requirements.strip(), lines=16, max_lines=30,
                            placeholder="Describe the app: who uses it, what they can do, and the rules it must enforce.\n"
                                        "Group features under short headings and list them with '-' bullets.",
                            elem_classes=["req-input"],
                        )
                        requirements_stats = gr.HTML(requirement_stats(requirements.strip()))
                with gr.Row():
                    build_button = gr.Button("Build app", variant="primary", size="lg", scale=3)
                    cancel_button = gr.Button("Cancel build", variant="stop", size="lg", scale=1, interactive=False)
                result = gr.HTML()
            with gr.Column(scale=6):
                with gr.Column(elem_classes=["section"]):
                    gr.HTML(section_title("2", "Build progress", "Each agent's task, live."))
                    progress = gr.HTML(render_progress())
                with gr.Column(elem_classes=["section"]):
                    gr.HTML(section_title("3", "Trace", "Flow steps, crews, tasks, agents, LLM and tool calls as they run."))
                    trace = gr.HTML(render_trace(None), elem_classes=["trace-box"])
                with gr.Column(elem_classes=["section"]):
                    gr.HTML(section_title("4", "Activity log", "Timestamped events from the build, newest at the bottom."))
                    log = gr.HTML(render_log(), elem_classes=["log-box"])
        gr.HTML("<div class='footer-note'>Built with CrewAI and Gradio · the generated app opens in a new tab when the build finishes</div>")

        requirements_box.change(requirement_stats, inputs=requirements_box, outputs=requirements_stats,
                                 show_progress="hidden", queue=False)
        example_button.click(lambda: requirements.strip(), outputs=requirements_box, queue=False)
        clear_button.click(lambda: "", outputs=requirements_box, queue=False)
        free_button.click(lambda: [FREE_PRESET[key] for key, _, _ in AGENTS], outputs=model_boxes)
        gpt_button.click(lambda: [GPT_PRESET[key] for key, _, _ in AGENTS], outputs=model_boxes)
        # Swap the buttons at once on click; the timer below corrects them if the build does not start.
        build_button.click(
            lambda: (gr.update(interactive=False), gr.update(interactive=True)),
            outputs=[build_button, cancel_button], queue=False, show_progress="hidden",
        ).then(
            build, inputs=[requirements_box, *model_boxes], outputs=[progress, trace, log, result], show_progress="hidden"
        )
        cancel_button.click(
            lambda: gr.update(interactive=False), outputs=cancel_button, queue=False, show_progress="hidden",
        ).then(cancel, show_progress="hidden")

        # Every open tab polls the shared run state, so a build started from
        # another tab (or the API) still shows its progress here.
        seen = gr.State(-1)
        buttons_seen = gr.State(None)
        timer = gr.Timer(1.0)
        timer.tick(
            refresh, inputs=seen, outputs=[progress, trace, log, result, seen], show_progress="hidden"
        )
        timer.tick(
            button_states, inputs=buttons_seen, outputs=[build_button, cancel_button, buttons_seen],
            show_progress="hidden",
        )
    return demo


def main() -> None:
    demo = create_ui().queue(default_concurrency_limit=None)
    if is_hosted():
        serve(demo, SANDBOX_APP_PORT, theme=build_theme(), css=CSS, head=HEAD_JS)
    else:
        demo.launch(theme=build_theme(), css=CSS, head=HEAD_JS, inbrowser=True)


if __name__ == "__main__":
    main()
