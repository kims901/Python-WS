EXAMPLES = [
    "Most popular AI Agent frameworks in 2026",
    "Most commercially successful Agentic AI implementations in 2026"
]

HEADER_HTML = """
<div class="dr-brand">
    <div class="dr-mark">
        <span class="dr-node dr-node-1"></span>
        <span class="dr-link dr-link-1"></span>
        <span class="dr-node dr-node-2"></span>
        <span class="dr-link dr-link-2"></span>
        <span class="dr-node dr-node-3"></span>
    </div>
    <div class="dr-titles">
        <h1>Deep Research</h1>
        <p>Autonomous multi-agent web investigation | Orchestrated by AI Agents</p>
    </div>
    <div class="dr-status">
        <span class="dr-pulse"></span>
        <span>agent online</span>
    </div>
</div>
<div class="dr-pipeline">
    <span class="dr-step">plan</span>
    <span class="dr-arrow">&rarr;</span>
    <span class="dr-step">search</span>
    <span class="dr-arrow">&rarr;</span>
    <span class="dr-step">synthesize</span>
    <span class="dr-arrow">&rarr;</span>
    <span class="dr-step">report</span>
</div>
"""

CSS = """
.gradio-container {
    --dr-bg: #08131c;
    --dr-surface: #0d1c27;
    --dr-surface-2: #122936;
    --dr-line: #28505e;
    --dr-line-soft: #1b3641;
    --dr-text: #e7f0f3;
    --dr-muted: #91aab4;
    --dr-purple: #2dd4bf;
    --dr-purple-bright: #5eead4;
    --dr-purple-deep: #0f766e;
    --dr-violet: #155e75;
    --dr-glow: rgba(45, 212, 191, 0.35);
    --dr-ok: #34d399;

    max-width: 1080px !important;
    margin: 0 auto !important;
    padding: 2.5rem 2rem 4rem !important;
    background: transparent !important;
    color: var(--dr-text) !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif !important;
}

body, gradio-app, .gradio-container-wrapper {
    background-color: #08131c !important;
    background-image:
        radial-gradient(ellipse 70% 45% at 76% -8%, rgba(13, 148, 136, 0.2), transparent 72%),
        radial-gradient(ellipse 48% 42% at 8% 22%, rgba(14, 116, 144, 0.1), transparent 75%),
        linear-gradient(30deg, transparent 49.65%, rgba(45, 212, 191, 0.035) 50%, transparent 50.35%),
        linear-gradient(150deg, transparent 49.65%, rgba(56, 189, 248, 0.03) 50%, transparent 50.35%),
        radial-gradient(circle, rgba(94, 234, 212, 0.2) 1px, transparent 1.8px) !important;
    background-size: auto, auto, 220px 190px, 220px 190px, 220px 190px !important;
    background-position: center, center, 0 0, 0 0, 0 0 !important;
    background-attachment: fixed !important;
}

/* === HEADER === */
.dr-brand {
    display: grid;
    grid-template-columns: auto 1fr auto;
    align-items: center;
    gap: 1.4rem;
    padding-bottom: 1.25rem;
    border-bottom: 1px solid var(--dr-line);
    margin-bottom: 1rem;
    position: relative;
}

.dr-brand::after {
    content: "";
    position: absolute;
    left: 0;
    bottom: -1px;
    width: 140px;
    height: 2px;
    background: linear-gradient(90deg, var(--dr-purple), transparent);
    box-shadow: 0 0 12px var(--dr-glow);
}

.dr-mark {
    display: flex;
    align-items: center;
    gap: 0;
}

.dr-node {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: var(--dr-purple);
    box-shadow: 0 0 10px var(--dr-glow);
    display: block;
    animation: dr-node-pulse 2.4s ease-in-out infinite;
}
.dr-node-2 { background: var(--dr-purple-bright); animation-delay: 0.4s; }
.dr-node-3 { background: var(--dr-violet); animation-delay: 0.8s; }

.dr-link {
    width: 14px;
    height: 2px;
    background: linear-gradient(90deg, var(--dr-purple), var(--dr-violet));
    display: block;
    opacity: 0.7;
}

@keyframes dr-node-pulse {
    0%, 100% { transform: scale(1);   opacity: 1; }
    50%      { transform: scale(1.35); opacity: 0.7; }
}

.dr-titles h1 {
    font-size: clamp(1.8rem, 4vw, 2.6rem);
    font-weight: 800;
    letter-spacing: -0.04em;
    margin: 0;
    line-height: 0.95;
    text-transform: uppercase;
    color: var(--dr-text);
    text-shadow: 0 0 24px rgba(45, 212, 191, 0.18);
}

.dr-sep {
    color: var(--dr-purple);
    font-weight: 300;
    margin: 0 0.04em;
    text-shadow: 0 0 14px var(--dr-glow);
}

.dr-titles p {
    font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin: 0.6rem 0 0;
    color: var(--dr-muted);
}

.dr-status {
    display: inline-flex;
    align-items: center;
    gap: 0.55rem;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.68rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #a7f3d0 !important;
    font-weight: 700;
    border: 1px solid rgba(52, 211, 153, 0.5);
    background: rgba(16, 185, 129, 0.12);
    padding: 0.4rem 0.75rem;
    border-radius: 999px;
}
.dr-status > span:last-child {
    color: #d1fae5 !important;
    opacity: 1 !important;
    text-shadow: 0 0 10px rgba(52, 211, 153, 0.22);
}

.dr-pulse {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--dr-ok);
    box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.6);
    animation: dr-ping 1.8s infinite;
}

@keyframes dr-ping {
    0%   { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.55); }
    70%  { box-shadow: 0 0 0 9px rgba(52, 211, 153, 0); }
    100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }
}

/* === PIPELINE STRIP === */
.dr-pipeline {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.6rem;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.68rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    margin-bottom: 2.25rem;
}

.dr-step {
    color: var(--dr-purple-bright);
    background: rgba(45, 212, 191, 0.08);
    border: 1px solid var(--dr-line);
    padding: 0.3rem 0.65rem;
    border-radius: 6px;
}

.dr-arrow { color: var(--dr-muted); }

/* === QUERY ROW === */
.dr-query-row {
    gap: 8px !important;
    align-items: center !important;
    background: var(--dr-surface) !important;
    border: 1px solid var(--dr-line) !important;
    border-radius: 14px !important;
    padding: 6px !important;
    box-shadow: 0 0 0 1px rgba(45, 212, 191, 0.05), 0 12px 40px rgba(0, 0, 0, 0.45) !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}

.dr-query-row:focus-within {
    border-color: var(--dr-purple) !important;
    box-shadow: 0 0 0 3px rgba(45, 212, 191, 0.16), 0 0 28px var(--dr-glow) !important;
}

#dr-query, #dr-query > div, #dr-query .wrap, #dr-query .form, #dr-query .block {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    border-radius: 0 !important;
}

#dr-query textarea, #dr-query input {
    background: transparent !important;
    color: var(--dr-text) !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.75rem 0.95rem !important;
    font-size: 0.9rem !important;
    font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, monospace !important;
    box-shadow: none !important;
    line-height: 1.45 !important;
    resize: none !important;
    min-height: 50px !important;
    caret-color: var(--dr-purple-bright) !important;
}

#dr-query textarea:focus, #dr-query input:focus {
    outline: none !important;
    box-shadow: none !important;
}

#dr-query textarea::placeholder, #dr-query input::placeholder {
    color: var(--dr-muted) !important;
    opacity: 1 !important;
}

#dr-run, #dr-run button, button#dr-run {
    flex: 0 0 148px !important;
    width: 148px !important;
    height: 50px !important;
    min-height: 50px !important;
    background: linear-gradient(135deg, var(--dr-purple-deep), var(--dr-purple)) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 9px !important;
    font-weight: 650 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.1em !important;
    font-size: 0.76rem !important;
    line-height: 1.2 !important;
    box-shadow: 0 0 22px var(--dr-glow) !important;
    transition: transform 0.1s, box-shadow 0.2s, filter 0.2s !important;
    min-width: 148px !important;
    padding: 0.6rem 0.8rem !important;
}

#dr-run:hover, #dr-run button:hover, button#dr-run:hover {
    filter: brightness(1.15) !important;
    box-shadow: 0 0 28px rgba(94, 234, 212, 0.4) !important;
}

#dr-run:active, #dr-run button:active, button#dr-run:active { transform: scale(0.98) !important; }
#dr-run:disabled, #dr-run button:disabled, button#dr-run:disabled {
    opacity: 0.7 !important;
    color: #d4e3e6 !important;
    cursor: wait !important;
}

#dr-cancel, #dr-cancel button, button#dr-cancel {
    flex: 0 0 142px !important;
    width: 142px !important;
    height: 50px !important;
    min-width: 142px !important;
    min-height: 50px !important;
    padding: 0.55rem 0.7rem !important;
    border: 1px solid rgba(248, 113, 113, 0.4) !important;
    border-radius: 9px !important;
    color: #fecaca !important;
    background: rgba(127, 29, 29, 0.18) !important;
    font-size: 0.76rem !important;
    line-height: 1.2 !important;
    font-weight: 600 !important;
    white-space: nowrap !important;
    box-shadow: none !important;
}
#dr-cancel:hover, #dr-cancel button:hover, button#dr-cancel:hover {
    border-color: rgba(248, 113, 113, 0.75) !important;
    background: rgba(127, 29, 29, 0.32) !important;
}

/* === EXAMPLES === */
.dr-examples-label {
    font-family: ui-monospace, SFMono-Regular, monospace;
    font-size: 0.65rem;
    letter-spacing: 0.28em;
    color: var(--dr-muted);
    text-transform: uppercase;
    margin: 2rem 0 0.85rem 0;
    display: flex;
    align-items: center;
    gap: 0.85rem;
}

.dr-examples-label::before { content: "$"; color: var(--dr-purple); }

.dr-examples-label::after {
    content: "";
    flex: 1;
    height: 1px;
    background: var(--dr-line-soft);
}

#dr-examples, #dr-examples > div, #dr-examples .wrap, #dr-examples .block {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    box-shadow: none !important;
}

#dr-examples label, #dr-examples .label-wrap, #dr-examples > div > .label-wrap {
    display: none !important;
}

#dr-examples table {
    border-collapse: separate !important;
    border-spacing: 0 !important;
    width: auto !important;
    background: transparent !important;
    border: none !important;
}

#dr-examples thead { display: none !important; }
#dr-examples tbody { background: transparent !important; }

#dr-examples tr {
    background: transparent !important;
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 8px !important;
    border: none !important;
}

#dr-examples td, #dr-examples button {
    background: var(--dr-surface) !important;
    border: 1px solid var(--dr-line) !important;
    padding: 0.65rem 1rem !important;
    cursor: pointer !important;
    transition: border-color 0.15s, color 0.15s, box-shadow 0.2s, transform 0.1s !important;
    font-size: 0.88rem !important;
    color: var(--dr-text) !important;
    border-radius: 999px !important;
    margin: 0 !important;
    text-align: left !important;
    box-shadow: none !important;
}

#dr-examples td:hover, #dr-examples button:hover {
    border-color: var(--dr-purple) !important;
    color: var(--dr-purple-bright) !important;
    box-shadow: 0 0 18px rgba(45, 212, 191, 0.2) !important;
    transform: translateY(-1px);
}

/* === TRACE TREE === */
#dr-traces { padding: 0 !important; background: transparent !important; }
.dr-results-column, .dr-trace-panel, .dr-report-panel { width: 100% !important; min-width: 0 !important; }
.dr-section-heading { align-items: center !important; gap: 1rem !important; margin: 1.8rem 0 0.85rem !important; }
.dr-section-heading > :first-child { flex: 1 1 auto !important; min-width: 0 !important; }
.dr-section-heading > :last-child { flex: 0 0 auto !important; width: auto !important; }
.dr-section-heading .dr-examples-label { flex: 1 1 auto; margin: 0 !important; }
.dr-section-heading .dr-examples-label::after { min-width: 2rem; }
#dr-run-status { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }
.dr-run-state {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    flex: 0 0 auto;
    padding: 0.38rem 0.7rem;
    border: 1px solid var(--dr-line);
    border-radius: 999px;
    color: var(--dr-muted);
    background: rgba(19, 13, 34, 0.8);
    font: 600 0.72rem ui-monospace, SFMono-Regular, Menlo, monospace;
    letter-spacing: 0.04em;
    white-space: nowrap;
}
.dr-run-state i { width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
.dr-run-state.is-active { color: var(--dr-purple-bright); border-color: rgba(45, 212, 191, 0.45); }
.dr-run-state.is-active i { animation: dr-status-blink 1.2s ease-in-out infinite; }
.dr-run-state.is-complete { color: var(--dr-ok); border-color: rgba(52, 211, 153, 0.35); }
.dr-run-state.is-failed { color: #ff8d8d; border-color: rgba(255, 141, 141, 0.4); }
.dr-run-state.is-cancelled { color: #fbbf77; border-color: rgba(251, 191, 119, 0.4); }
.dr-run-state.is-ready { color: var(--dr-muted); }
@keyframes dr-status-blink { 50% { opacity: 0.25; } }
#dr-toggle-trace {
    align-self: center !important;
    flex: 0 0 140px !important;
    width: 140px !important;
    margin: 0 !important;
}
#dr-toggle-trace, #dr-toggle-trace button, button#dr-toggle-trace {
    flex: 0 0 140px !important;
    width: 140px !important;
    min-width: 140px !important;
    min-height: 40px !important;
    padding: 0.55rem 1rem !important;
    border: 1px solid var(--dr-line) !important;
    border-radius: 8px !important;
    color: var(--dr-text) !important;
    background: var(--dr-surface) !important;
    box-shadow: none !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    transition: border-color 0.15s ease, background-color 0.15s ease !important;
}
#dr-toggle-trace:hover, #dr-toggle-trace button:hover, button#dr-toggle-trace:hover {
    border-color: var(--dr-purple) !important;
    background: var(--dr-surface-2) !important;
}
#dr-download-pdf, #dr-download-pdf button, button#dr-download-pdf {
    flex: 0 0 126px !important;
    width: 126px !important;
    min-width: 126px !important;
    min-height: 38px !important;
    padding: 0.45rem 0.7rem !important;
    border: 1px solid var(--dr-line) !important;
    border-radius: 8px !important;
    color: var(--dr-text) !important;
    background: var(--dr-surface) !important;
    box-shadow: none !important;
    font-size: 0.76rem !important;
    font-weight: 600 !important;
}
#dr-download-pdf:hover, #dr-download-pdf button:hover, button#dr-download-pdf:hover {
    border-color: var(--dr-purple) !important;
    background: var(--dr-surface-2) !important;
}
.dr-trace-view {
    max-height: 78vh;
    overflow: auto;
    scrollbar-width: thin;
    scrollbar-color: #527885 #12232e;
    color: var(--dr-text);
    background: rgba(6, 16, 24, 0.96);
    border: 1px solid var(--dr-line);
    border-radius: 12px;
    box-shadow: 0 0 24px rgba(13, 148, 136, 0.1);
}
.dr-trace-view::-webkit-scrollbar { width: 10px; height: 10px; }
.dr-trace-view::-webkit-scrollbar-track { background: #12232e; border-radius: 8px; }
.dr-trace-view::-webkit-scrollbar-thumb { background: #527885; border: 2px solid #12232e; border-radius: 8px; }
.dr-trace-view::-webkit-scrollbar-thumb:hover { background: #76a1ad; }
.dr-trace-head, .dr-span-row {
    min-height: 48px;
    display: grid;
    grid-template-columns: minmax(180px, 1fr) 88px minmax(140px, 34%);
    align-items: center;
    gap: 14px;
    padding: 0.55rem 1rem;
}
.dr-trace-head { border-bottom: 1px solid var(--dr-line-soft); }
.dr-trace-summary {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.65rem;
    padding: 0.8rem 1rem;
    border-bottom: 1px solid var(--dr-line-soft);
    background: rgba(18, 41, 54, 0.58);
}
.dr-trace-metric {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0.3rem;
    min-width: 0;
}
.dr-trace-metric-count { display: flex; align-items: baseline; gap: 0.45rem; }
.dr-trace-metric strong { color: var(--dr-purple-bright); font-size: 0.95rem; font-variant-numeric: tabular-nums; }
.dr-trace-metric-count span { color: var(--dr-text); font-size: 0.76rem; font-weight: 600; }
.dr-trace-metric small { color: var(--dr-muted); font-size: 0.66rem; line-height: 1.4; overflow-wrap: anywhere; }
.dr-trace-tree-controls {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    padding: 0.6rem 1rem 0.2rem;
    color: var(--dr-muted);
    font-size: 0.72rem;
}
.dr-trace-tree-controls button {
    padding: 0 !important;
    border: 0 !important;
    color: var(--dr-purple-bright) !important;
    background: transparent !important;
    font-size: inherit !important;
    font-weight: 600 !important;
    cursor: pointer !important;
}
.dr-trace-tree-controls button:hover { color: var(--dr-text) !important; text-decoration: underline; }
.dr-trace-id { font: 0.82rem ui-monospace, SFMono-Regular, Menlo, monospace; color: var(--dr-muted); }
.dr-trace-status, .dr-duration { color: var(--dr-muted); text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.dr-trace-status { font-size: 0.85rem; }
.dr-span { border-bottom: 1px solid rgba(143, 132, 176, 0.13); }
.dr-span:last-child { border-bottom: 0; }
.dr-span summary { list-style: none; cursor: pointer; }
.dr-span summary::-webkit-details-marker { display: none; }
.dr-span summary .dr-span-label::before { content: "⌄"; display: inline-block; width: 1.15rem; color: var(--dr-muted); }
.dr-span:not([open]) summary .dr-span-label::before { content: "›"; }
.dr-span-label { min-width: 0; overflow-wrap: anywhere; color: var(--dr-text); }
.dr-span-children { padding-left: 1.5rem; border-left: 1px solid var(--dr-line-soft); margin-left: 1.2rem; }
.dr-span:not(:has(> summary)) .dr-span-label { padding-left: 1.15rem; }
.dr-bar-track { position: relative; display: block; height: 10px; border-radius: 999px; background: rgba(143, 132, 176, 0.18); overflow: hidden; }
.dr-bar-track i { position: absolute; top: 1px; bottom: 1px; border-radius: 999px; background: #5f5b66; }
.dr-agent .dr-bar-track i { background: #19b6cf; }
.dr-tool .dr-bar-track i, .dr-function .dr-bar-track i { background: #4acb79; }
.dr-response .dr-bar-track i { background: #6096ff; }
.dr-mcp .dr-bar-track i, .dr-handoff .dr-bar-track i { background: #f0ad55; }
.dr-error .dr-span-label { color: #ff8d8d; }
.dr-trace-empty { padding: 1rem; color: var(--dr-muted); font-size: 0.9rem; }

/* === REPORT (agent output console) === */
#dr-report {
    margin-top: 2.5rem !important;
    padding: 0 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: var(--dr-text) !important;
    min-height: 40px;
}

#dr-report > div, #dr-report .prose {
    background: transparent !important;
    color: var(--dr-text) !important;
}

#dr-report .prose {
    --tw-prose-body: var(--dr-text);
    --tw-prose-headings: var(--dr-purple-bright);
    --tw-prose-bullets: var(--dr-purple-bright);
    --tw-prose-counters: var(--dr-purple-bright);
    --tw-prose-td-borders: var(--dr-line-soft);
}

#dr-report:not(:empty) {
    background: var(--dr-surface) !important;
    border: 1px solid var(--dr-line) !important;
    border-left: 3px solid var(--dr-purple) !important;
    border-radius: 12px !important;
    padding: 1.5rem 1.75rem !important;
    box-shadow: 0 0 28px rgba(13, 148, 136, 0.12) !important;
}

#dr-report h1 {
    font-size: 1.85rem;
    font-weight: 800;
    color: var(--dr-purple-bright);
    border-bottom: 1px solid var(--dr-line);
    padding-bottom: 0.45rem;
    margin: 1rem 0;
    letter-spacing: -0.025em;
}

#dr-report h2 {
    font-size: 1.3rem;
    color: var(--dr-purple);
    font-weight: 700;
    margin-top: 1.75rem;
    letter-spacing: -0.015em;
}

#dr-report h3 {
    font-size: 1.05rem;
    color: var(--dr-text);
    font-weight: 700;
    margin-top: 1.5rem;
}

#dr-report p { line-height: 1.7; color: var(--dr-text); }
#dr-report strong, #dr-report b { color: #ffffff !important; font-weight: 700; }
#dr-report em, #dr-report i { color: var(--dr-text) !important; }

#dr-report a {
    color: var(--dr-purple-bright);
    text-decoration: underline;
    text-decoration-thickness: 1px;
    text-underline-offset: 3px;
}

#dr-report a:hover { color: #ffffff; text-shadow: 0 0 10px var(--dr-glow); }

#dr-report code {
    background: var(--dr-surface-2);
    border: 1px solid var(--dr-line);
    color: var(--dr-purple-bright);
    padding: 0.1rem 0.4rem;
    font-size: 0.9em;
    border-radius: 6px;
}

#dr-report pre {
    background: #061018;
    border: 1px solid var(--dr-line);
    border-radius: 10px;
    padding: 1rem 1.25rem;
}

#dr-report blockquote {
    border-left: 3px solid var(--dr-violet) !important;
    background: var(--dr-surface-2);
    padding: 0.9rem 1.25rem;
    margin: 1rem 0;
    color: var(--dr-text);
    border-radius: 0 10px 10px 0;
}

#dr-report ul, #dr-report ol { padding-left: 1.5rem; }
#dr-report li { margin: 0.3rem 0; line-height: 1.6; color: var(--dr-text) !important; }
#dr-report li::marker { color: var(--dr-purple); }

#dr-report table {
    border-collapse: collapse;
    border: 1px solid var(--dr-line);
    border-radius: 8px;
}

#dr-report th, #dr-report td {
    border: 1px solid var(--dr-line-soft);
    padding: 0.5rem 0.85rem;
    text-align: left;
    color: var(--dr-text) !important;
}

#dr-report th {
    background: var(--dr-surface-2);
    font-weight: 700;
    color: var(--dr-purple-bright);
}

#dr-report hr { border-color: var(--dr-line); }

/* Gradio's built-in "generating" shimmer, tinted to match */
#dr-report.generating, .generating {
    border-color: var(--dr-purple) !important;
}

footer { display: none !important; }

::selection { background: rgba(45, 212, 191, 0.28); color: #ffffff; }

@media (max-width: 700px) {
    .gradio-container { padding: 1.5rem 1rem 3rem !important; }
    .dr-brand { grid-template-columns: auto 1fr; }
    .dr-status { display: none; }
    .dr-query-row { flex-direction: column !important; }
    .dr-section-heading { gap: 0.5rem !important; }
    .dr-run-state { padding: 0.3rem 0.5rem; font-size: 0.66rem; }
    #dr-run, #dr-run button, button#dr-run,
    #dr-cancel, #dr-cancel button, button#dr-cancel {
        flex: 1 1 auto !important;
        width: 100% !important;
    }
    .dr-trace-summary { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.65rem 0.4rem; padding: 0.7rem; }
    .dr-trace-head, .dr-span-row { grid-template-columns: minmax(110px, 1fr) 72px; gap: 8px; padding: 0.55rem 0.7rem; }
    .dr-bar-track { grid-column: 1 / -1; }
    .dr-span-children { padding-left: 0.7rem; margin-left: 0.6rem; }
}
"""

JS = """
() => {
    if (!window.__drTraceControlsBound) {
        window.__drTraceControlsBound = true;
        document.addEventListener("click", (event) => {
            const control = event.target.closest("[data-trace-action]");
            if (!control) return;
            event.preventDefault();
            const trace = control.closest(".dr-trace-view");
            if (!trace) return;
            const expanded = control.dataset.traceAction === "expand";
            trace.querySelectorAll(".dr-trace-tree details").forEach((span) => {
                span.open = expanded;
            });
            control.dataset.traceAction = expanded ? "collapse" : "expand";
            control.textContent = expanded ? "Collapse all" : "Expand all";
        });
    }
    const focus = () => {
        const el = document.querySelector("#dr-query textarea, #dr-query input");
        if (el) { el.focus(); return true; }
        return false;
    };
    if (!focus()) {
        let tries = 0;
        const i = setInterval(() => {
            if (focus() || ++tries > 20) clearInterval(i);
        }, 100);
    }
}
"""
