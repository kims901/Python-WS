import gradio as gr
from dotenv import load_dotenv
from research_manager import ResearchManager
from styles import CSS, JS, EXAMPLES, HEADER_HTML
from gradio.themes import Base


load_dotenv(override=True)


async def run(query: str):
    async for traces, content, complete in ResearchManager().run(query):
        if complete:
            saved_report = content if not content.startswith("Research failed:") else gr.skip()
            state_label = "Failed" if content.startswith("Research failed:") else "Completed"
            yield (
                traces,
                run_state_html(state_label),
                content,
                gr.update(visible=False),
                gr.update(visible=True),
                gr.update(visible=True, value="Show trace"),
                False,
                saved_report,
            )
        else:
            yield (
                traces,
                run_state_html("In Progress", active=True),
                "",
                gr.update(visible=True),
                gr.update(visible=False),
                gr.update(visible=False),
                True,
                gr.skip(),
            )


def run_state_html(label: str, active: bool = False) -> str:
    if active:
        return '<span class="dr-run-state is-active"><i></i>In Progress</span>'
    state_class = "is-failed" if label == "Failed" else "is-complete" if label == "Completed" else "is-ready"
    return f'<span class="dr-run-state {state_class}">{label}</span>'


def toggle_trace(is_visible: bool):
    show_trace = not is_visible
    return (
        gr.update(visible=show_trace),
        gr.update(value="Hide trace" if show_trace else "Show trace"),
        show_trace,
    )


def restore_report(saved_report: str | None):
    if saved_report:
        return (
            saved_report,
            gr.update(visible=False),
            gr.update(visible=True),
            gr.update(visible=True, value="Show trace"),
            False,
            run_state_html("Completed"),
        )
    return (
        "",
        gr.update(visible=True),
        gr.update(visible=False),
        gr.update(visible=False),
        True,
        run_state_html("Ready"),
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

    gr.HTML('<div class="dr-examples-label">Try one</div>')
    gr.Examples(examples=EXAMPLES, inputs=query_textbox, elem_id="dr-examples")

    with gr.Column(elem_classes="dr-results-column"):
        with gr.Column(elem_classes="dr-trace-panel") as trace_panel:
            with gr.Row(elem_classes="dr-section-heading"):
                gr.HTML('<div class="dr-examples-label">Trace</div>')
                trace_status = gr.HTML(run_state_html("Ready"), elem_id="dr-run-status")
            traces = gr.HTML(
                value='<div class="dr-trace-empty">Trace spans appear here while the investigation runs.</div>',
                elem_id="dr-traces",
            )
        with gr.Column(elem_classes="dr-report-panel", visible=False) as report_panel:
            with gr.Row(elem_classes="dr-section-heading"):
                gr.HTML('<div class="dr-examples-label">Research report</div>')
                toggle_trace_button = gr.Button("Show trace", visible=False, elem_id="dr-toggle-trace")
            report = gr.Markdown(elem_id="dr-report")
    trace_visible = gr.State(True)
    saved_report = gr.BrowserState(default_value="", storage_key="deep-research-report")

    run_outputs = [traces, trace_status, report, trace_panel, report_panel, toggle_trace_button, trace_visible, saved_report]
    run_button.click(run, inputs=query_textbox, outputs=run_outputs)
    query_textbox.submit(run, inputs=query_textbox, outputs=run_outputs)
    toggle_trace_button.click(
        toggle_trace,
        inputs=trace_visible,
        outputs=[trace_panel, toggle_trace_button, trace_visible],
    )
    ui.load(
        restore_report,
        inputs=saved_report,
        outputs=[report, trace_panel, report_panel, toggle_trace_button, trace_visible, trace_status],
    )


if __name__ == "__main__":
    ui.launch(css=CSS, js=JS, theme=Base(primary_hue="cyan", secondary_hue="teal", neutral_hue="slate"))
