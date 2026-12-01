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
        <h1>Deep<span class="dr-sep">/</span>Research</h1>
        <p>Autonomous multi-agent web investigation</p>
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
    --dr-bg: #0a0712;
    --dr-surface: #130d22;
    --dr-surface-2: #1b1230;
    --dr-line: #3b2a66;
    --dr-line-soft: #261a44;
    --dr-text: #ece8f7;
    --dr-muted: #8f84b0;
    --dr-purple: #a855f7;
    --dr-purple-bright: #c084fc;
    --dr-purple-deep: #7c3aed;
    --dr-violet: #6d28d9;
    --dr-glow: rgba(168, 85, 247, 0.45);
    --dr-ok: #34d399;

    max-width: 1080px !important;
    margin: 0 auto !important;
    padding: 2.5rem 2rem 4rem !important;
    background: transparent !important;
    color: var(--dr-text) !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif !important;
}

body, gradio-app, .gradio-container-wrapper {
    background-color: #0a0712 !important;
    background-image:
        radial-gradient(ellipse 70% 40% at 50% -10%, rgba(124, 58, 237, 0.35), transparent 70%),
        linear-gradient(rgba(168, 85, 247, 0.05) 1px, transparent 1px),
        linear-gradient(90deg, rgba(168, 85, 247, 0.05) 1px, transparent 1px) !important;
    background-size: auto, 40px 40px, 40px 40px !important;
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
    text-shadow: 0 0 24px rgba(168, 85, 247, 0.35);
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
    color: var(--dr-ok);
    border: 1px solid rgba(52, 211, 153, 0.35);
    background: rgba(52, 211, 153, 0.08);
    padding: 0.4rem 0.75rem;
    border-radius: 999px;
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
    background: rgba(168, 85, 247, 0.1);
    border: 1px solid var(--dr-line);
    padding: 0.3rem 0.65rem;
    border-radius: 6px;
}

.dr-arrow { color: var(--dr-muted); }

/* === QUERY ROW === */
.dr-query-row {
    gap: 0 !important;
    align-items: stretch !important;
    background: var(--dr-surface) !important;
    border: 1px solid var(--dr-line) !important;
    border-radius: 14px !important;
    padding: 6px !important;
    box-shadow: 0 0 0 1px rgba(168, 85, 247, 0.05), 0 12px 40px rgba(0, 0, 0, 0.45) !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}

.dr-query-row:focus-within {
    border-color: var(--dr-purple) !important;
    box-shadow: 0 0 0 3px rgba(168, 85, 247, 0.18), 0 0 32px var(--dr-glow) !important;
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
    padding: 1rem 1.1rem !important;
    font-size: 1.05rem !important;
    font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, monospace !important;
    box-shadow: none !important;
    line-height: 1.45 !important;
    resize: none !important;
    min-height: 54px !important;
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

#dr-run {
    background: linear-gradient(135deg, var(--dr-purple-deep), var(--dr-purple)) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.14em !important;
    font-size: 0.82rem !important;
    box-shadow: 0 0 22px var(--dr-glow) !important;
    transition: transform 0.1s, box-shadow 0.2s, filter 0.2s !important;
    min-width: 150px !important;
    padding: 1rem 1.5rem !important;
}

#dr-run:hover {
    filter: brightness(1.15) !important;
    box-shadow: 0 0 34px rgba(192, 132, 252, 0.7) !important;
}

#dr-run:active { transform: scale(0.97) !important; }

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
    box-shadow: 0 0 18px rgba(168, 85, 247, 0.3) !important;
    transform: translateY(-1px);
}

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

#dr-report:not(:empty) {
    background: var(--dr-surface) !important;
    border: 1px solid var(--dr-line) !important;
    border-left: 3px solid var(--dr-purple) !important;
    border-radius: 12px !important;
    padding: 1.5rem 1.75rem !important;
    box-shadow: 0 0 30px rgba(124, 58, 237, 0.15) !important;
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
    background: #07040e;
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
#dr-report li { margin: 0.3rem 0; line-height: 1.6; }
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

::selection { background: rgba(168, 85, 247, 0.4); color: #ffffff; }

@media (max-width: 700px) {
    .gradio-container { padding: 1.5rem 1rem 3rem !important; }
    .dr-brand { grid-template-columns: auto 1fr; }
    .dr-status { display: none; }
    .dr-query-row { flex-direction: column !important; }
    #dr-run { width: 100% !important; }
}
"""

JS = """
() => {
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
