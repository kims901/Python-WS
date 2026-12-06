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


def _span_name(event) -> tuple[str, str]:
    """(label, kind) of the span a CrewAI start event opens."""
    kind = event.type
    if kind == "flow_started":
        return event.flow_name or "Flow", "flow"
    if kind == "method_execution_started":
        return event.method_name, "step"
    if kind == "crew_kickoff_started":
        return event.crew_name or "Crew", "crew"
    if kind == "task_started":
        return event.task_name or getattr(event.task, "name", None) or "task", "task"
    if kind == "agent_execution_started":
        return (getattr(event.agent, "role", None) or event.agent_role or "Agent").strip(), "agent"
    if kind == "llm_call_started":
        return short_name(event.model or "") or "LLM", "llm"
    return event.tool_name, "tool"


def _register_trace_events(emit) -> None:
    """Send each CrewAI start/end event as a trace span to the UI.

    CrewAI gives every start event an event_id and parent_event_id, and sets
    started_event_id on the matching end event, so the spans nest as they ran.
    """
    from crewai.events import (
        AgentExecutionCompletedEvent,
        AgentExecutionErrorEvent,
        AgentExecutionStartedEvent,
        CrewKickoffCompletedEvent,
        CrewKickoffFailedEvent,
        CrewKickoffStartedEvent,
        FlowFinishedEvent,
        FlowStartedEvent,
        LLMCallCompletedEvent,
        LLMCallFailedEvent,
        LLMCallStartedEvent,
        MethodExecutionFailedEvent,
        MethodExecutionFinishedEvent,
        MethodExecutionStartedEvent,
        TaskCompletedEvent,
        TaskFailedEvent,
        TaskStartedEvent,
        ToolUsageErrorEvent,
        ToolUsageFinishedEvent,
        ToolUsageStartedEvent,
        crewai_event_bus,
    )

    starts = (
        FlowStartedEvent, MethodExecutionStartedEvent, CrewKickoffStartedEvent, TaskStartedEvent,
        AgentExecutionStartedEvent, LLMCallStartedEvent, ToolUsageStartedEvent,
    )
    ends = (
        FlowFinishedEvent, MethodExecutionFinishedEvent, CrewKickoffCompletedEvent, TaskCompletedEvent,
        AgentExecutionCompletedEvent, LLMCallCompletedEvent, ToolUsageFinishedEvent,
    )
    failures = (
        MethodExecutionFailedEvent, CrewKickoffFailedEvent, TaskFailedEvent,
        AgentExecutionErrorEvent, LLMCallFailedEvent, ToolUsageErrorEvent,
    )

    def on_start(source, event):
        name, kind = _span_name(event)
        emit("span_start", id=event.event_id, parent=event.parent_event_id, name=name, span_kind=kind,
             at=event.timestamp.timestamp())

    def on_end(error: bool):
        def handler(source, event):
            if event.started_event_id:
                emit("span_end", id=event.started_event_id, error=error, at=event.timestamp.timestamp())
        return handler

    for event_type in starts:
        crewai_event_bus.on(event_type)(on_start)
    for event_type in ends:
        crewai_event_bus.on(event_type)(on_end(False))
    for event_type in failures:
        crewai_event_bus.on(event_type)(on_end(True))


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

        _register_trace_events(emit)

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
