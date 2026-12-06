"""Collect live trace spans and render them as a nested timeline.

The build runs in its own process (engineering_team.runner). It turns CrewAI's
start/end events into span events and sends them over the event pipe; the UI
process feeds them in here with start_trace / start_span / end_span and shows
render_trace() in the Trace section.
"""

from __future__ import annotations

import secrets
from datetime import datetime
from html import escape
from threading import RLock

_traces: dict[str, dict] = {}
_lock = RLock()


def make_trace_id() -> str:
    """Build a trace ID: 'trace_' followed by 32 hexadecimal characters."""
    return f"trace_{secrets.token_hex(16)}"


def _now() -> float:
    return datetime.now().timestamp()


def start_trace(trace_id: str, name: str = "Build trace") -> None:
    """Register a new trace. Finished traces are cleared; one still running is kept."""
    with _lock:
        for old_id in [key for key, item in _traces.items() if item["ended"] is not None]:
            del _traces[old_id]
        _traces[trace_id] = {"id": trace_id, "name": name, "started": _now(), "ended": None, "spans": {}}


def start_span(
    trace_id: str,
    span_id: str,
    parent: str | None,
    name: str,
    kind: str,
    started: float | None = None,
) -> None:
    """Record a span that has started. kind is one of: flow, step, crew, task, agent, llm, tool."""
    started = started or _now()
    entry = {
        "id": span_id,
        "parent": parent,
        "name": name,
        "kind": kind,
        "started": started,
        "ended": None,
        "error": False,
        "children": [],
    }
    with _lock:
        trace = _traces.setdefault(
            trace_id, {"id": trace_id, "name": "Build trace", "started": started, "ended": None, "spans": {}}
        )
        trace["spans"][span_id] = entry


def end_span(trace_id: str, span_id: str, error: bool = False, ended: float | None = None) -> None:
    """Mark a span finished, and failed when error is True."""
    with _lock:
        trace = _traces.get(trace_id)
        entry = trace and trace["spans"].get(span_id)
        if entry:
            entry["ended"] = ended or _now()
            entry["error"] = entry["error"] or error


def finish_trace(trace_id: str) -> None:
    """Mark the trace complete, closing spans left open by a failure or cancel."""
    with _lock:
        item = _traces.get(trace_id)
        if not item or item["ended"] is not None:
            return
        now = _now()
        item["ended"] = now
        for span in item["spans"].values():
            if span["ended"] is None:
                span["ended"], span["error"] = now, True


def render_trace(trace_id: str | None, show_spans: bool = True) -> str:
    """Render trace metadata and, optionally, its expandable span tree."""
    if not trace_id:
        return '<div class="dr-trace-empty">The trace of each agent, task, LLM call and tool call appears here once the build starts.</div>'
    with _lock:
        source = _traces.get(trace_id)
        if not source:
            return '<div class="dr-trace-empty">This trace is no longer available. Traces are cleared when a new build starts.</div>'
        # Rebuild each child list for this render. Reusing the stored lists makes
        # every polling refresh append the same spans again, causing duplicates.
        trace = {
            **source,
            "spans": {key: {**value, "children": []} for key, value in source["spans"].items()},
        }

    spans = trace["spans"]
    roots = []
    for span in spans.values():
        parent = spans.get(span["parent"])
        (parent["children"] if parent else roots).append(span)
    for span in spans.values():
        span["children"].sort(key=lambda child: child["started"])
    roots.sort(key=lambda item: item["started"])

    finished = trace["ended"] is not None
    now = _now()
    start = min([trace["started"], *(span["started"] for span in spans.values())])
    end = max([now if not finished else trace["ended"], *(span["ended"] or now for span in spans.values())])
    total = max(end - start, 0.001)
    short_id = escape(str(trace_id)[-24:])

    def duration(span):
        seconds = max((span["ended"] or now) - span["started"], 0)
        if seconds < 10:
            return f"{seconds * 1000:.0f} ms"
        if seconds < 120:
            return f"{seconds:.1f} s"
        minutes, rest = divmod(int(seconds), 60)
        return f"{minutes}m {rest:02d}s"

    def node(span):
        left = max(0, min(100, (span["started"] - start) / total * 100))
        width = max(0.7, min(100 - left, ((span["ended"] or now) - span["started"]) / total * 100))
        running = " dr-running" if span["ended"] is None else ""
        classes = f"dr-span dr-{escape(span['kind'])}{running}" + (" dr-error" if span["error"] else "")
        label = escape(str(span["name"]))
        kind = f'<span class="dr-kind">{escape(span["kind"])}</span>'
        bar = f'<span class="dr-bar-track"><i style="left:{left:.2f}%;width:{width:.2f}%"></i></span>'
        children = "".join(node(child) for child in span["children"])
        row = (f'<div class="dr-span-row"><span class="dr-span-label">{kind}{label}</span>'
               f'<span class="dr-duration">{duration(span)}</span>{bar}</div>')
        if children:
            # Expanded while running so progress is visible; collapsed once the trace ends.
            expanded = "" if finished and span["kind"] not in ("flow", "step") else " open"
            return f'<details class="{classes}"{expanded}><summary>{row}</summary><div class="dr-span-children">{children}</div></details>'
        return f'<div class="{classes}">{row}</div>'

    status = "In progress…" if not finished else f"{total:.1f} s"
    content = "".join(node(span) for span in roots) if show_spans else ""
    if show_spans and not content:
        content = '<div class="dr-trace-empty">Waiting for trace spans…</div>'

    summary = ""
    if spans:
        def names(kind):
            return sorted({span["name"] for span in spans.values() if span["kind"] == kind})

        def count(kind):
            return sum(span["kind"] == kind for span in spans.values())

        errors = sum(span["error"] for span in spans.values())
        metrics = (
            (len(names("agent")), "Agents", names("agent")),
            (count("task"), "Tasks", names("task")),
            (count("llm"), "LLM calls", names("llm")),
            (count("tool"), "Tool calls", names("tool")),
        )
        summary = '<div class="dr-trace-summary">' + "".join(
            f'<div class="dr-trace-metric"><div class="dr-trace-metric-count"><strong>{number}</strong><span>{label}</span></div>'
            f'<small>{escape(", ".join(items)) if items else "None"}</small></div>'
            for number, label, items in metrics
        ) + "</div>"
        if errors:
            summary += f'<div class="dr-trace-errors">{errors} span{"s" if errors != 1 else ""} failed</div>'

    tree_controls = (
        '<div class="dr-trace-tree-controls">'
        '<button type="button" data-trace-action="expand">Expand all</button>'
        '<button type="button" data-trace-action="collapse">Collapse all</button>'
        '</div>'
    ) if spans and show_spans else ""
    tree_html = f'<div class="dr-trace-tree">{content}</div>' if show_spans else ""
    return (f'<section class="dr-trace-view"><header class="dr-trace-head"><span class="dr-trace-id">{short_id}</span>'
            f'<span class="dr-trace-status">{escape(status)}</span><span class="dr-bar-track dr-root-bar"><i style="left:0;width:100%"></i></span></header>'
            f'{summary}{tree_controls}{tree_html}</section>')
