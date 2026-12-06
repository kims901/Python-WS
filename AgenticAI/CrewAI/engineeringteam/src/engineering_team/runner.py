"""Run one crew build in its own process, so the UI can cancel it by stopping the process.

The UI writes the job as JSON on stdin: {"requirements": str, "models": {agent_key: model}}.
Progress is written as one JSON object per line to the file descriptor named by
ENGINEERING_EVENTS_FD; stdout and stderr keep CrewAI's normal verbose log.
"""
import json
import os
import signal
import sys
import threading
import time

from engineering_team.model import short_name
from engineering_team.tools.sandbox_tools import kill_active_runs, reset_sandbox


def _on_terminate(signum, frame):
    # Cancelled from the UI: stop any sandbox script an agent started, then exit at once
    # (os._exit skips cleanup that could wait on in-flight model requests).
    kill_active_runs()
    os._exit(128 + signum)


def _exit_when_ui_exits(ui_pid: int) -> None:
    # If the UI that started this build dies, stop too: nobody could cancel it otherwise.
    while True:
        time.sleep(2)
        if os.getppid() != ui_pid:
            kill_active_runs()
            os._exit(1)


def main() -> None:
    signal.signal(signal.SIGTERM, _on_terminate)
    threading.Thread(target=_exit_when_ui_exits, args=(os.getppid(),), daemon=True).start()

    job = json.load(sys.stdin)
    events = os.fdopen(int(os.environ["ENGINEERING_EVENTS_FD"]), "w", buffering=1)
    write_lock = threading.Lock()

    def emit(kind: str, **data) -> None:
        with write_lock:
            events.write(json.dumps({"kind": kind, **data}) + "\n")
            events.flush()

    try:
        from crewai.events import (
            TaskCompletedEvent,
            TaskFailedEvent,
            TaskStartedEvent,
            ToolUsageStartedEvent,
            crewai_event_bus,
        )

        from engineering_team.crew import EngineeringTeam
        from engineering_team.flow import PIPELINE, STEP_NAMES, run_flow
        from engineering_team.requirements import build_requirements

        @crewai_event_bus.on(TaskStartedEvent)
        def _started(source, event):
            emit("task_started", task=event.task_name)

        @crewai_event_bus.on(TaskCompletedEvent)
        def _completed(source, event):
            output = getattr(event, "output", None)
            emit("task_completed", task=event.task_name, output=getattr(output, "raw", None) or str(output or ""))

        @crewai_event_bus.on(TaskFailedEvent)
        def _failed(source, event):
            emit("task_failed", task=event.task_name, error=str(getattr(event, "error", "")))

        @crewai_event_bus.on(ToolUsageStartedEvent)
        def _tool(source, event):
            emit("tool", agent=(event.agent_role or "").strip(), tool=event.tool_name)

        team = EngineeringTeam(models=job["models"])
        emit("tasks", tasks=[
            {
                "name": task_name,
                "agent": team.agents_config[agent_key]["role"].strip(),  # type: ignore[index]
                "model": short_name(team._config(agent_key).get("llm", "")),
                "step": step,
                "step_name": STEP_NAMES[step],
            }
            for task_name, agent_key, step in PIPELINE
        ])
        emit("log", text="Resetting sandbox")
        reset_sandbox()
        emit("log", text="Engineering Lead takes charge: design, then delegation")
        run_flow(build_requirements(job["requirements"]), job["models"])
        crewai_event_bus.flush()  # deliver the last task events before reporting the end
        emit("finished")
    except Exception as e:
        emit("error", message=f"{type(e).__name__}: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
