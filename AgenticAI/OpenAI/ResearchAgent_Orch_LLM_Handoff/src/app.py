import gradio as gr
from dotenv import load_dotenv
from research_manager import ResearchManager
from ui_assets import CSS, JS, EXAMPLES, HEADER_HTML
from tracing.log_tracer import finish_trace, render_trace
from gradio.themes import Base
from pdf_export import create_report_pdf


load_dotenv(override=True)


async def run(query: str):
    async for traces, content, complete, trace_id in ResearchManager().run(query):
        if complete:
            state_label = "Failed" if content.startswith("Research failed:") else "Completed"
            yield (
                traces,
                run_state_html(state_label),
                content,
                gr.update(visible=True),
                gr.update(visible=True),
                gr.update(visible=True, value="Hide trace"),
                gr.update(visible=not content.startswith("Research failed:")),
                True,
                content if state_label == "Completed" else "",
                gr.update(visible=False),
                gr.update(interactive=True),
                gr.update(interactive=True),
                trace_id,
                trace_id,
                state_label,
            )
        else:
            yield (
                traces,
                run_state_html("In Progress", active=True),
                "",
                gr.update(visible=True),
                gr.update(visible=False),
                gr.update(visible=False, value="Hide trace"),
                gr.update(visible=False),
                True,
                "",
                gr.update(visible=True),
                gr.update(interactive=False),
                gr.update(interactive=False),
                trace_id,
                trace_id,
                "In Progress",
            )


def run_state_html(label: str, active: bool = False) -> str:
    if active:
        return '<span class="dr-run-state is-active"><i></i>In Progress</span>'
    state_class = {
        "Failed": "is-failed",
        "Completed": "is-complete",
        "Cancelled": "is-cancelled",
    }.get(label, "is-ready")
    return f'<span class="dr-run-state {state_class}">{label}</span>'


def toggle_trace(is_visible: bool, trace_id: str | None):
    show_trace = not is_visible
    return (
        render_trace(trace_id, show_spans=show_trace) if trace_id else '<div class="dr-trace-empty">No trace is available.</div>',
        gr.update(value="Hide trace" if show_trace else "Show trace"),
        show_trace,
    )


def cancel_research(trace_id: str | None):
    if trace_id:
        finish_trace(trace_id)
        traces = render_trace(trace_id)
    else:
        traces = '<div class="dr-trace-empty">Research cancelled.</div>'
    return (
        traces,
        run_state_html("Cancelled"),
        gr.update(visible=True),
        gr.update(visible=False),
        gr.update(visible=True, value="Hide trace"),
        True,
        gr.update(visible=False),
        gr.update(interactive=True),
        gr.update(interactive=True),
        trace_id or "",
        "Cancelled",
    )


def restore_report(saved_report: str | None, saved_trace_id: str | None, saved_status: str | None):
    trace_id = saved_trace_id or None
    traces = render_trace(trace_id) if trace_id else '<div class="dr-trace-empty">Trace spans appear here while the investigation runs.</div>'
    has_trace = bool(trace_id)
    state_label = saved_status if saved_status in {"In Progress", "Completed", "Failed", "Cancelled"} else "Ready"
    if saved_report:
        return (
            traces,
            saved_report,
            gr.update(visible=True),
            gr.update(visible=True),
            gr.update(visible=True, value="Hide trace"),
            gr.update(visible=True),
            True,
            run_state_html(state_label),
            trace_id,
        )
    return (
        traces,
        "",
        gr.update(visible=True),
        gr.update(visible=False),
        gr.update(visible=has_trace, value="Hide trace"),
        gr.update(visible=False),
        True,
        run_state_html(state_label),
        trace_id,
    )


with gr.Blocks(title="Deep Research") as ui:
    gr.HTML(HEADER_HTML)

    with gr.Row(elem_classes="dr-query-row"):
        query_textbox = gr.Textbox(
            placeholder="Type a research question...",
            show_label=False,
            container=False,
            autofocus=True,
            elem_id="dr-query",
            scale=5,
        )
        run_button = gr.Button("Investigate", variant="primary", elem_id="dr-run", scale=1)
        cancel_button = gr.Button("Cancel research", variant="secondary", visible=False, elem_id="dr-cancel")

    gr.HTML('<div class="dr-examples-label">Try one</div>')
    gr.Examples(examples=EXAMPLES, inputs=query_textbox, elem_id="dr-examples")

    with gr.Column(elem_classes="dr-results-column"):
        with gr.Column(elem_classes="dr-trace-panel") as trace_panel:
            with gr.Row(elem_classes="dr-section-heading"):
                gr.HTML('<div class="dr-examples-label">Trace</div>')
                trace_status = gr.HTML(run_state_html("Ready"), elem_id="dr-run-status")
                toggle_trace_button = gr.Button("Hide trace", visible=False, elem_id="dr-toggle-trace")
            traces = gr.HTML(
                value='<div class="dr-trace-empty">Trace spans appear here while the investigation runs.</div>',
                elem_id="dr-traces",
            )
        with gr.Column(elem_classes="dr-report-panel", visible=False) as report_panel:
            with gr.Row(elem_classes="dr-section-heading"):
                gr.HTML('<div class="dr-examples-label">Research report</div>')
                pdf_button = gr.DownloadButton("Download PDF", visible=False, size="sm", elem_id="dr-download-pdf")
            report = gr.Markdown(elem_id="dr-report")
    trace_visible = gr.State(True)
    saved_report = gr.BrowserState(default_value="", storage_key="deep-research-report")
    saved_trace_id = gr.BrowserState(default_value="", storage_key="deep-research-trace-id")
    saved_status = gr.BrowserState(default_value="Ready", storage_key="deep-research-status")
    active_trace_id = gr.State(None)

    run_outputs = [
        traces,
        trace_status,
        report,
        trace_panel,
        report_panel,
        toggle_trace_button,
        pdf_button,
        trace_visible,
        saved_report,
        cancel_button,
        run_button,
        query_textbox,
        active_trace_id,
        saved_trace_id,
        saved_status,
    ]
    run_click = run_button.click(run, inputs=query_textbox, outputs=run_outputs)
    run_submit = query_textbox.submit(run, inputs=query_textbox, outputs=run_outputs)
    cancel_button.click(
        cancel_research,
        inputs=active_trace_id,
        outputs=[traces, trace_status, trace_panel, report_panel, toggle_trace_button, trace_visible, cancel_button, run_button, query_textbox, saved_trace_id, saved_status],
        cancels=[run_click, run_submit],
    )
    toggle_trace_button.click(
        toggle_trace,
        inputs=[trace_visible, active_trace_id],
        outputs=[traces, toggle_trace_button, trace_visible],
    )
    pdf_button.click(
        create_report_pdf,
        inputs=saved_report,
        outputs=pdf_button,
        show_progress="minimal",
    )
    ui.load(
        restore_report,
        inputs=[saved_report, saved_trace_id, saved_status],
        outputs=[traces, report, trace_panel, report_panel, toggle_trace_button, pdf_button, trace_visible, trace_status, active_trace_id],
    )


if __name__ == "__main__":
    ui.launch(css=CSS, js=JS, theme=Base(primary_hue="cyan", secondary_hue="teal", neutral_hue="slate"))
