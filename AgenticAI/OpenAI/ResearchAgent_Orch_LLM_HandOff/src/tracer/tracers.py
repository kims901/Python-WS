"""Collect live trace spans and render them as a nested timeline."""

from __future__ import annotations

from datetime import datetime
from html import escape
from threading import RLock

from agents import TracingProcessor, Trace, Span


_traces: dict[str, dict] = {}
_lock = RLock()


def make_trace_id() -> str:
    """Build the 32 character hexadecimal ID expected by OpenAI tracing."""
    import secrets

    return f"trace_{secrets.token_hex(16)}"


def _value(obj, name, default=None):
    return getattr(obj, name, default) if obj is not None else default


def _when(value):
    if isinstance(value, datetime):
        return value.timestamp()
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
        except ValueError:
            return None
    return None


def _span_label(span):
    data = _value(span, "span_data")
    kind = str(_value(data, "type", "span") or "span")
    name = _value(data, "name") or _value(data, "operation")
    if kind == "turn":
        return "turn", "turn"
    if kind == "task":
        return str(name or "task"), "task"
    if kind == "mcp_tools":
        return f"List MCP tools · {_value(data, 'server') or 'server'}", "mcp"
    if kind == "agent" and name:
        return str(name), "agent"
    if kind in {"function", "custom"} and name:
        return str(name), "tool"
    if kind == "response" or "generation" in kind or "model" in kind:
        response = _value(data, "response")
        model = _value(data, "model") or _value(response, "model")
        suffix = f" · {model}" if model else ""
        return f"POST /v1/responses{suffix}", "response"
    if kind == "handoff":
        target = _value(data, "to_agent")
        return (f"Handoff · {target}" if target else "Handoff"), "handoff"
    return (str(name) if name else kind.replace("_", " ").title()), kind


class LogTracer(TracingProcessor):
    """Keep span hierarchy, status, and timing for the live Gradio trace view."""

    def _trace_id(self, item):
        return _value(item, "trace_id")

    def on_trace_start(self, trace: Trace) -> None:
        trace_id = self._trace_id(trace)
        with _lock:
            # A new research run clears finished traces. Runs still in progress
            # (for example another visitor's) are kept so their live view keeps working.
            for old_id in [key for key, item in _traces.items() if item["ended"] is not None]:
                del _traces[old_id]
            _traces[trace_id] = {
                "id": trace_id,
                "name": _value(trace, "name", "Research trace"),
                "started": datetime.now().timestamp(),
                "ended": None,
                "spans": {},
            }

    def on_trace_end(self, trace: Trace) -> None:
        with _lock:
            item = _traces.get(self._trace_id(trace))
            if item:
                item["ended"] = datetime.now().timestamp()

    def on_span_start(self, span: Span) -> None:
        trace_id = self._trace_id(span)
        data = _value(span, "span_data")
        label, kind = _span_label(span)
        mcp_data = _value(data, "mcp_data")
        mcp_server = _value(data, "server")
        if isinstance(mcp_data, dict):
            mcp_server = mcp_server or mcp_data.get("server") or mcp_data.get("server_name")
        handoff_from = _value(data, "from_agent") if kind == "handoff" else None
        handoff_to = _value(data, "to_agent") if kind == "handoff" else None
        started = _when(_value(span, "started_at")) or datetime.now().timestamp()
        entry = {
            "id": _value(span, "span_id"),
            "parent": _value(span, "parent_id"),
            "name": label,
            "kind": kind,
            "mcp_server": str(mcp_server) if mcp_server else None,
            "handoff_from": str(handoff_from) if handoff_from else None,
            "handoff_to": str(handoff_to) if handoff_to else None,
            "started": started,
            "ended": None,
            "error": bool(_value(span, "error")),
            "children": [],
        }
        with _lock:
            trace = _traces.setdefault(trace_id, {"id": trace_id, "name": "Research trace", "started": started, "ended": None, "spans": {}})
            trace["spans"][entry["id"]] = entry

    def on_span_end(self, span: Span) -> None:
        trace_id = self._trace_id(span)
        ended = _when(_value(span, "ended_at")) or datetime.now().timestamp()
        with _lock:
            trace = _traces.get(trace_id)
            entry = trace and trace["spans"].get(_value(span, "span_id"))
            if entry:
                entry["ended"] = ended
                entry["error"] = bool(_value(span, "error"))

    def force_flush(self) -> None:
        pass

    def shutdown(self) -> None:
        pass


def render_trace(trace_id: str, show_spans: bool = True) -> str:
    """Render trace metadata and, optionally, its expandable span tree."""
    with _lock:
        source = _traces.get(trace_id)
        if not source:
            # New runs register their trace before the first render, so a missing
            # trace was cleared by a later run or lost in a server restart.
            return '<div class="dr-trace-empty">This trace is no longer available. Traces are cleared when a new research run starts.</div>'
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

    # The SDK wraps Runner.run in a generic "Agent workflow" task. OpenAI's
    # trace view starts at the trace ID and shows the actual manager span below it.
    if len(roots) == 1 and roots[0]["name"].lower() == "agent workflow":
        roots = roots[0]["children"]

    finished = trace["ended"] is not None
    agent_count = len({span["name"] for span in spans.values() if span["kind"] == "agent"})
    tool_count = sum(span["kind"] == "tool" for span in spans.values())
    mcp_server_names = {
        span["mcp_server"] for span in spans.values() if span.get("mcp_server")
    }
    mcp_server_names.update(
        span["name"].split("·", 1)[-1].strip()
        for span in spans.values()
        if span["kind"] == "mcp" and "·" in span["name"]
    )
    handoff_count = sum(span["kind"] == "handoff" for span in spans.values())
    agent_names = sorted({span["name"] for span in spans.values() if span["kind"] == "agent"})
    tool_names = sorted({span["name"] for span in spans.values() if span["kind"] == "tool"})
    handoff_names = set()
    for span in spans.values():
        if span["kind"] != "handoff":
            continue
        recipient = span["handoff_to"]
        if not recipient and span["handoff_from"] == "Research Manager":
            recipient = next((name for name in agent_names if "notification" in name.lower()), None)
        handoff_names.add(recipient or span["name"])

    now = datetime.now().timestamp()
    start = min([trace["started"], *(span["started"] for span in spans.values())])
    end = max([now if trace["ended"] is None else trace["ended"], *(span["ended"] or now for span in spans.values())])
    total = max(end - start, 0.001)
    short_id = escape(str(trace_id)[-24:])

    def duration(span):
        seconds = max((span["ended"] or now) - span["started"], 0)
        return f"{seconds * 1000:.0f} ms" if seconds < 10 else f"{seconds:.2f} s"

    def node(span, depth=0):
        left = max(0, min(100, (span["started"] - start) / total * 100))
        width = max(0.7, min(100 - left, ((span["ended"] or now) - span["started"]) / total * 100))
        classes = f"dr-span dr-{escape(span['kind'])}" + (" dr-error" if span["error"] else "")
        label = escape(str(span["name"]))
        bar = f'<span class="dr-bar-track"><i style="left:{left:.2f}%;width:{width:.2f}%"></i></span>'
        children = "".join(node(child, depth + 1) for child in span["children"])
        row = f'<div class="dr-span-row"><span class="dr-span-label">{label}</span><span class="dr-duration">{duration(span)}</span>{bar}</div>'
        if children:
            expanded = "" if finished else " open"
            return f'<details class="{classes}"{expanded}><summary>{row}</summary><div class="dr-span-children">{children}</div></details>'
        return f'<div class="{classes}">{row}</div>'

    status = "In progress…" if trace["ended"] is None else f"{total:.2f} s"
    content = "".join(node(span) for span in roots) if show_spans else ""
    if show_spans and not content:
        content = '<div class="dr-trace-empty">Waiting for trace spans…</div>'
    summary = ""
    if spans:
        metrics = (
            (agent_count, "Agents", agent_names),
            (tool_count, "Tool calls", tool_names),
            (len(mcp_server_names), "MCP servers", sorted(mcp_server_names)),
            (handoff_count, "Handoffs", sorted(handoff_names)),
        )
        summary = '<div class="dr-trace-summary">' + "".join(
            f'<div class="dr-trace-metric"><div class="dr-trace-metric-count"><strong>{count}</strong><span>{label}</span></div>'
            f'<small>{escape(", ".join(names)) if names else "None"}</small></div>'
            for count, label, names in metrics
        ) + "</div>"
    tree_controls = (
        '<div class="dr-trace-tree-controls">'
        '<button type="button" data-trace-action="expand">Expand all</button>'
        '</div>'
    ) if finished and spans and show_spans else ""
    tree_html = f'<div class="dr-trace-tree">{content}</div>' if show_spans else ""
    return (f'<section class="dr-trace-view"><header class="dr-trace-head"><span class="dr-trace-id">{short_id}</span>'
            f'<span class="dr-trace-status">{escape(status)}</span><span class="dr-bar-track dr-root-bar"><i style="left:0;width:100%"></i></span></header>'
            f'{summary}{tree_controls}{tree_html}</section>')


def finish_trace(trace_id: str) -> None:
    """Mark the local trace snapshot complete before rendering its final view."""
    with _lock:
        item = _traces.get(trace_id)
        if item and item["ended"] is None:
            item["ended"] = datetime.now().timestamp()
