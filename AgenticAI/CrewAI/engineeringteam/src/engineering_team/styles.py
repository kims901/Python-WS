"""Styles and themes.

Two parts:
- the look of the Engineering Team builder UI (ui.py): CSS, header, Gradio theme;
- the style catalogue and theme rules given to the agents for the app they build (main.build_requirements).
"""
import gradio as gr

# ===========================================================================
# Builder UI (ui.py)
# ===========================================================================

CSS = """
:root, .dark { --accent: #4f46e5; --accent-2: #0ea5e9; }
.gradio-container { max-width: 1320px !important; margin: 0 auto !important;
    font-family: "Inter", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif !important; }

/* Header */
.hero { display: flex; align-items: center; justify-content: space-between; gap: 24px; flex-wrap: wrap;
    padding: 22px 28px; border-radius: 14px; color: #f8fafc;
    background: radial-gradient(circle at 85% 0%, rgba(14,165,233,.35), transparent 45%),
                linear-gradient(120deg, #0f172a 0%, #1e1b4b 55%, #312e81 100%);
    box-shadow: 0 10px 30px rgba(15,23,42,.18); }
.hero-brand { display: flex; align-items: center; gap: 16px; }
.hero-logo { width: 48px; height: 48px; border-radius: 12px; display: grid; place-items: center; flex: none;
    background: linear-gradient(135deg, #6366f1, #0ea5e9); box-shadow: 0 6px 16px rgba(99,102,241,.45); }
.hero h1 { margin: 0 !important; font-size: 24px !important; font-weight: 700 !important; color: #f8fafc !important;
    letter-spacing: -.01em; }
.hero p { margin: 4px 0 0 !important; font-size: 14px !important; color: #cbd5e1 !important; }
.pipeline { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; font-size: 12px; font-weight: 600; }
.pipeline span.step-chip { padding: 5px 11px; border-radius: 999px; color: #e0e7ff;
    background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.16); }
.pipeline span.arrow { color: #64748b; }

/* Section cards */
.section { border: 1px solid var(--border-color-primary) !important; border-radius: 12px !important;
    background: var(--block-background-fill) !important; padding: 18px !important;
    box-shadow: 0 1px 2px rgba(15,23,42,.05); }
.section-title { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
.section-title .num { width: 24px; height: 24px; border-radius: 7px; display: grid; place-items: center;
    background: var(--accent); color: #fff; font-size: 12px; font-weight: 700; }
.section-title h3 { margin: 0 !important; font-size: 15px !important; font-weight: 650 !important;
    color: var(--body-text-color) !important; }
.section-sub { font-size: 13px; color: var(--body-text-color-subdued); margin: 0 0 6px 34px; }

/* Compact model bar */
.models-bar { margin: 12px 0 4px !important; padding: 8px 12px !important; gap: 10px !important; align-items: center !important;
    border: 1px solid var(--border-color-primary) !important; border-radius: 12px !important;
    background: var(--block-background-fill) !important; box-shadow: 0 1px 2px rgba(15,23,42,.05); }
.models-title { font-size: 13px; font-weight: 700; color: var(--body-text-color); line-height: 1.2; }
.models-title small { display: block; font-size: 11px; font-weight: 500; color: var(--body-text-color-subdued); }
.models-bar .form { background: transparent !important; border: none !important; box-shadow: none !important;
    gap: 10px !important; }
.model-pick { padding: 0 !important; background: transparent !important; border: none !important; }
.model-pick span[data-testid="block-info"] { background: transparent !important; padding: 0 2px !important; }
.model-pick span[data-testid="block-info"] { font-size: 11px !important; font-weight: 600 !important; margin-bottom: 3px !important;
    color: var(--body-text-color-subdued) !important; text-transform: uppercase; letter-spacing: .04em; }
.model-pick .wrap { border: 1px solid var(--border-color-primary) !important; border-radius: 8px !important; }
.model-pick .wrap-inner { padding: 0 6px !important; }
.model-pick input { margin: 5px 4px !important; font-size: 13px !important; }
.presets { justify-content: flex-end !important; }
.presets .row, .presets > div { gap: 6px !important; flex-wrap: nowrap !important; }
button.pill { border-radius: 999px !important; font-size: 12px !important; font-weight: 600 !important;
    padding: 5px 12px !important; border: 1px solid #c7d2fe !important; background: #eef2ff !important; color: #3730a3 !important; }
button.pill:hover { background: #e0e7ff !important; }
.footer-note { text-align: center; font-size: 12px; color: var(--body-text-color-subdued); padding: 8px 0 2px; }

/* Progress */
.empty { padding: 36px 16px; text-align: center; color: var(--body-text-color-subdued); font-size: 14px;
    border: 1px dashed var(--border-color-primary); border-radius: 10px; }
.overall { margin-bottom: 14px; }
.overall-label { font-weight: 600; font-size: 13px; margin-bottom: 6px; color: var(--body-text-color); }
.bar { height: 8px; border-radius: 4px; background: var(--border-color-primary); overflow: hidden; }
.fill { height: 100%; background: linear-gradient(90deg, #6366f1, #0ea5e9); transition: width .4s ease; }
.step-head { display: flex; align-items: center; gap: 8px; margin: 14px 0 8px; font-size: 12px; font-weight: 700;
    text-transform: uppercase; letter-spacing: .05em; color: var(--body-text-color-subdued); }
.step-head:first-of-type { margin-top: 4px; }
.parallel { text-transform: none; letter-spacing: 0; font-size: 11px; font-weight: 600; padding: 1px 8px;
    border-radius: 999px; background: #e0f2fe; color: #075985; border: 1px solid #bae6fd; }
.card { border: 1px solid var(--border-color-primary); border-left: 4px solid #94a3b8; border-radius: 10px;
        padding: 12px 14px; margin-bottom: 10px; background: var(--background-fill-primary); }
.card.running { border-left-color: #f59e0b; box-shadow: 0 0 0 3px rgba(245,158,11,.12); }
.card.done { border-left-color: #16a34a; }
.card.failed { border-left-color: #dc2626; }
.card.cancelled { border-left-color: #64748b; opacity: .8; }
.card-head { display: flex; align-items: center; gap: 12px; }
.step { width: 28px; height: 28px; border-radius: 8px; display: grid; place-items: center; flex: none;
        background: #eef2ff; color: #4338ca; font-weight: 700; font-size: 13px; border: 1px solid #c7d2fe; }
.who { flex: 1; }
.agent { font-weight: 650; color: var(--body-text-color); }
.model { font-weight: 600; font-size: 11px; color: #4338ca; background: #eef2ff; padding: 2px 8px;
         border-radius: 999px; margin-left: 6px; border: 1px solid #c7d2fe; }
.task { font-size: 13px; color: var(--body-text-color-subdued); text-transform: capitalize; }
.badge { padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; white-space: nowrap; }
.badge-waiting { background: #f1f5f9; color: #475569; }
.badge-running { background: #fef3c7; color: #92400e; animation: pulse 1.6s ease-in-out infinite; }
.badge-done { background: #dcfce7; color: #166534; }
.badge-failed { background: #fee2e2; color: #991b1b; }
.badge-cancelled { background: #e2e8f0; color: #334155; }
@keyframes pulse { 50% { opacity: .55; } }
.meta { font-size: 12px; color: var(--body-text-color-subdued); margin: 6px 0 0 40px; }
.activity { font-size: 12px; color: #0284c7; margin: 4px 0 0 40px; }
.card details { margin: 8px 0 0 40px; }
.card summary { cursor: pointer; font-size: 13px; color: var(--body-text-color); }
.card pre, .result pre { white-space: pre-wrap; max-height: 320px; overflow: auto; font-size: 12px;
        background: var(--background-fill-secondary); color: var(--body-text-color); padding: 10px; border-radius: 6px; }
.result { padding: 12px 14px; border-radius: 10px; font-weight: 600; font-size: 14px; }
.result.info { background: #e0f2fe; color: #075985; }
.result.ok { background: #dcfce7; color: #166534; }
.result.ok a { color: #166534; text-decoration: underline; }
.result.err { background: #fee2e2; color: #991b1b; }
.result.warn { background: #fef3c7; color: #92400e; }

/* Requirements editor */
.section .section-sub { margin-bottom: 0; }
.req-editor { border: 1px solid var(--border-color-primary) !important; border-radius: 10px !important;
    overflow: hidden; background: var(--background-fill-primary) !important; box-shadow: none !important;
    transition: border-color .15s, box-shadow .15s; margin-top: 2px !important; gap: 0 !important; padding: 0 !important; }
.req-editor:focus-within { border-color: var(--accent) !important; box-shadow: 0 0 0 3px rgba(79,70,229,.15) !important; }
/* Strip the borders, padding and radius Gradio puts on every block inside the group */
.req-editor .styler, .req-editor .block, .req-editor .form, .req-editor .html-container, .req-editor .prose {
    border: none !important; border-radius: 0 !important; box-shadow: none !important; padding: 0 !important;
    margin: 0 !important; gap: 0 !important; min-height: 0 !important; background: transparent !important; }
.req-toolbar { align-items: center !important; flex-wrap: nowrap !important; gap: 4px !important; padding: 4px 6px 4px 12px !important;
    border-bottom: 1px solid var(--border-color-primary) !important; background: var(--background-fill-secondary) !important; }
.req-toolbar > * { background: transparent !important; flex: 0 0 auto !important; min-width: 0 !important; }
.req-toolbar > *:first-child { flex: 1 1 auto !important; }
.req-label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em;
    color: var(--body-text-color-subdued); }
button.req-tool { white-space: nowrap !important; font-size: 12px !important; font-weight: 600 !important;
    padding: 3px 10px !important; min-height: 0 !important; line-height: 1.4 !important; border-radius: 6px !important;
    width: auto !important; min-width: 0 !important; box-shadow: none !important;
    border: 1px solid transparent !important; background: transparent !important; color: var(--body-text-color-subdued) !important; }
button.req-tool:hover { border-color: var(--border-color-primary) !important; background: var(--background-fill-primary) !important;
    color: var(--body-text-color) !important; }
.req-input textarea { border: none !important; box-shadow: none !important; border-radius: 0 !important;
    background: var(--background-fill-primary) !important; padding: 10px 14px !important; font-size: 14px !important;
    line-height: 1.5 !important; resize: vertical; color: var(--body-text-color) !important; }
.req-input textarea::placeholder { color: var(--body-text-color-subdued); opacity: .7; }
.req-footer { display: flex; justify-content: space-between; align-items: center; padding: 5px 12px;
    font-size: 12px; color: var(--body-text-color-subdued); border-top: 1px solid var(--border-color-primary);
    background: var(--background-fill-secondary); font-variant-numeric: tabular-nums; }
.req-hint::before { content: "●"; margin-right: 6px; font-size: 9px; vertical-align: 1px; }
.req-hint.ok::before { color: #16a34a; }
.req-hint.low::before { color: #f59e0b; }

/* Trace: the component wrapper scrolls, so its scroll position survives each live re-render */
.trace-box { max-height: 460px; overflow-y: auto !important; }

/* Activity log: same card look as Build progress and Trace; the wrapper scrolls */
.log-box { max-height: 340px; overflow-y: auto !important; }
.log-list { border: 1px solid var(--border-color-primary); border-radius: 8px; background: var(--background-fill-primary);
    padding: 4px 0; font-size: 12px; }
.log-row { display: grid; grid-template-columns: 64px minmax(0, 1fr); gap: 10px; padding: 4px 12px;
    border-left: 3px solid transparent; line-height: 1.5; }
.log-row:nth-child(even) { background: var(--background-fill-secondary); }
.log-time { font-family: ui-monospace, "SF Mono", Menlo, monospace; color: var(--body-text-color-subdued);
    font-variant-numeric: tabular-nums; }
.log-text { color: var(--body-text-color); white-space: pre-wrap; overflow-wrap: anywhere; }
.log-row.log-ok { border-left-color: #16a34a; }
.log-row.log-warn { border-left-color: #f59e0b; }
.log-row.log-err { border-left-color: #dc2626; }
.log-row.log-err .log-text { color: #b91c1c; }
.dr-trace-empty { padding: 28px 16px; text-align: center; color: var(--body-text-color-subdued); font-size: 14px;
    border: 1px dashed var(--border-color-primary); border-radius: 10px; }
.dr-trace-view { font-size: 12px; color: var(--body-text-color); }
.dr-trace-head { display: grid; grid-template-columns: auto auto 1fr; align-items: center; gap: 10px; margin-bottom: 10px; }
.dr-trace-id { font-family: ui-monospace, "SF Mono", Menlo, monospace; color: var(--body-text-color-subdued); }
.dr-trace-status { font-weight: 700; }
.dr-trace-summary { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; margin-bottom: 10px; }
.dr-trace-metric { border: 1px solid var(--border-color-primary); border-radius: 8px; padding: 8px 10px;
    background: var(--background-fill-primary); min-width: 0; }
.dr-trace-metric-count { display: flex; align-items: baseline; gap: 6px; }
.dr-trace-metric-count strong { font-size: 18px; color: var(--accent); }
.dr-trace-metric-count span { font-weight: 600; }
.dr-trace-metric small { display: block; margin-top: 2px; color: var(--body-text-color-subdued);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.dr-trace-errors { color: #991b1b; background: #fee2e2; border-radius: 6px; padding: 4px 10px; margin-bottom: 8px;
    font-weight: 600; display: inline-block; }
.dr-trace-tree-controls { display: flex; gap: 6px; margin-bottom: 6px; }
.dr-trace-tree-controls button { font-size: 11px; font-weight: 600; padding: 3px 10px; border-radius: 999px; cursor: pointer;
    border: 1px solid #c7d2fe; background: #eef2ff; color: #3730a3; }
.dr-trace-tree { border: 1px solid var(--border-color-primary); border-radius: 8px; padding: 6px 8px;
    background: var(--background-fill-primary); }
.dr-span-children { margin-left: 14px; border-left: 1px dashed var(--border-color-primary); padding-left: 6px; }
.dr-span > summary { list-style: none; cursor: pointer; }
.dr-span > summary::-webkit-details-marker { display: none; }
.dr-span-row { display: grid; grid-template-columns: minmax(0, 1fr) 64px 38%; align-items: center; gap: 8px;
    padding: 3px 4px 3px 16px; border-radius: 5px; position: relative; }
.dr-span-row:hover { background: var(--background-fill-secondary); }
details.dr-span > summary .dr-span-row::before { content: "▸"; position: absolute; left: 3px; color: var(--body-text-color-subdued); }
details.dr-span[open] > summary .dr-span-row::before { content: "▾"; }
.dr-span-label { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.dr-kind { display: inline-block; min-width: 40px; margin-right: 6px; padding: 0 5px; border-radius: 4px; text-align: center;
    font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: .03em; background: #f1f5f9; color: #475569; }
.dr-duration { text-align: right; font-variant-numeric: tabular-nums; color: var(--body-text-color-subdued); }
.dr-bar-track { position: relative; height: 8px; border-radius: 4px; background: var(--border-color-primary); overflow: hidden; }
.dr-bar-track i { position: absolute; top: 0; bottom: 0; border-radius: 4px; background: #94a3b8; }
.dr-root-bar i { background: linear-gradient(90deg, #6366f1, #0ea5e9); }
.dr-flow > .dr-span-row .dr-kind, .dr-flow > summary .dr-kind { background: #e0e7ff; color: #3730a3; }
.dr-step > summary .dr-kind, .dr-step > .dr-span-row .dr-kind { background: #ede9fe; color: #5b21b6; }
.dr-crew > summary .dr-kind, .dr-crew > .dr-span-row .dr-kind { background: #e0f2fe; color: #075985; }
.dr-task > summary .dr-kind, .dr-task > .dr-span-row .dr-kind { background: #fef3c7; color: #92400e; }
.dr-agent > summary .dr-kind, .dr-agent > .dr-span-row .dr-kind { background: #dcfce7; color: #166534; }
.dr-llm > summary .dr-kind, .dr-llm > .dr-span-row .dr-kind { background: #fae8ff; color: #86198f; }
.dr-tool > summary .dr-kind, .dr-tool > .dr-span-row .dr-kind { background: #ffedd5; color: #9a3412; }
.dr-flow > summary .dr-bar-track i, .dr-step > summary .dr-bar-track i { background: #6366f1; }
.dr-crew > summary .dr-bar-track i, .dr-task > summary .dr-bar-track i { background: #0ea5e9; }
.dr-agent > summary .dr-bar-track i, .dr-agent > .dr-span-row .dr-bar-track i { background: #16a34a; }
.dr-llm > .dr-span-row .dr-bar-track i, .dr-llm > summary .dr-bar-track i { background: #c026d3; }
.dr-tool > .dr-span-row .dr-bar-track i, .dr-tool > summary .dr-bar-track i { background: #ea580c; }
.dr-running > summary .dr-bar-track i, .dr-running > .dr-span-row .dr-bar-track i { animation: pulse 1.6s ease-in-out infinite; }
.dr-error > summary .dr-span-label, .dr-error > .dr-span-row .dr-span-label { color: #dc2626; }
.dr-error > summary .dr-bar-track i, .dr-error > .dr-span-row .dr-bar-track i { background: #dc2626; }
"""

# Expand/collapse every span of the trace tree. Delegated from the document because
# the trace HTML is replaced on each refresh (scripts inside gr.HTML do not run).
HEAD_JS = """
<script>
// Keep the activity log pinned to the newest line, unless the reader has scrolled up.
const pinned = new WeakMap();
document.addEventListener("scroll", (event) => {
  const box = event.target;
  if (box.classList && box.classList.contains("log-box")) {
    pinned.set(box, box.scrollHeight - box.scrollTop - box.clientHeight < 24);
  }
}, true);
new MutationObserver(() => {
  document.querySelectorAll(".log-box").forEach((box) => {
    if (pinned.get(box) !== false) box.scrollTop = box.scrollHeight;
  });
}).observe(document.documentElement, { childList: true, subtree: true });
document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-trace-action]");
  if (!button) return;
  const open = button.dataset.traceAction === "expand";
  button.closest(".dr-trace-view").querySelectorAll("details.dr-span").forEach((d) => { d.open = open; });
});
</script>
"""

LOGO_SVG = (
    "<svg width='26' height='26' viewBox='0 0 24 24' fill='none' stroke='#fff' stroke-width='2' "
    "stroke-linecap='round' stroke-linejoin='round'><path d='M12 2 2 7l10 5 10-5-10-5Z'/>"
    "<path d='m2 17 10 5 10-5'/><path d='m2 12 10 5 10-5'/></svg>"
)

HEADER_HTML = f"""
<div class='hero'>
  <div class='hero-brand'>
    <div class='hero-logo'>{LOGO_SVG}</div>
    <div>
      <h1>Engineering Team</h1>
      <p>An AI crew led by the Engineering Lead designs, builds and tests a working app from your requirements.</p>
    </div>
  </div>
  <div class='pipeline'>
    <span class='step-chip'>Lead: design &amp; delegate</span><span class='arrow'>→</span>
    <span class='step-chip'>Backend ∥ Frontend</span><span class='arrow'>→</span>
    <span class='step-chip'>Tests ∥ Integration</span><span class='arrow'>→</span>
    <span class='step-chip'>Launch</span>
  </div>
</div>
"""


def section_title(number: str, title: str, subtitle: str = "") -> str:
    sub = f"<div class='section-sub'>{subtitle}</div>" if subtitle else ""
    return f"<div class='section-title'><span class='num'>{number}</span><h3>{title}</h3></div>{sub}"


def build_theme() -> gr.themes.Base:
    return gr.themes.Base(
        primary_hue="indigo", secondary_hue="sky", neutral_hue="slate", radius_size="md", text_size="md",
    ).set(
        body_background_fill="#f5f7fb",
        body_background_fill_dark="#0b1020",
        block_background_fill="#ffffff",
        block_background_fill_dark="#111827",
        block_border_width="0px",
        block_shadow="none",
        block_label_background_fill="transparent",
        block_label_background_fill_dark="transparent",
        block_label_text_color="#334155",
        block_label_text_color_dark="#cbd5e1",
        block_label_text_weight="600",
        block_label_border_width="0px",
        input_background_fill="#f8fafc",
        input_background_fill_dark="#0f172a",
        input_border_color="#e2e8f0",
        input_border_color_dark="#334155",
        button_primary_background_fill="linear-gradient(90deg, #4f46e5, #0284c7)",
        button_primary_background_fill_hover="linear-gradient(90deg, #4338ca, #0369a1)",
        button_primary_text_color="#ffffff",
        button_secondary_background_fill="#ffffff",
        button_secondary_background_fill_dark="#1f2937",
        button_secondary_border_color="#cbd5e1",
        button_secondary_border_color_dark="#374151",
        button_secondary_text_color="#1e293b",
        button_secondary_text_color_dark="#e2e8f0",
        button_cancel_background_fill="#fff1f2",
        button_cancel_background_fill_hover="#ffe4e6",
        button_cancel_text_color="#be123c",
        button_cancel_border_color="#fecdd3",
    )


# ===========================================================================
# Generated app: style catalogue and theme requirements for the agents
# ===========================================================================

# ---------------------------------------------------------------------------
# UI style catalogue: the frontend engineer picks the look of the Gradio app
# from the kind of product described in `requirements`.
# Each entry: keywords that identify the domain, and the visual direction.
# ---------------------------------------------------------------------------
UI_STYLES = {
    "trading": {
        "keywords": ["trading", "trade", "stock", "share", "portfolio", "broker", "crypto", "forex", "invest"],
        "style": """Professional trading-platform look, like a real brokerage or exchange terminal.
Dark navy/charcoal background, monospace or tabular numerals for prices and quantities,
green for gains/buy and red for losses/sell, a top header bar showing account balance, portfolio value and P&L,
a ticker strip of supported symbols with current prices, compact data-dense tables for holdings and transactions,
order-ticket style Buy/Sell panel with clearly coloured Buy (green) and Sell (red) buttons, and metric cards for key figures.""",
    },
    "gaming": {
        "keywords": ["game", "gaming", "player", "level", "score", "quest", "arcade", "puzzle", "rpg"],
        "style": """Game-style UI. Bold, playful and high-energy: dark background with neon accents (cyan, magenta, lime),
chunky rounded buttons with glow/hover effects, a pixel or display font for headings, HUD-style stat bars
(health, score, level, coins), emoji or icon badges, and celebratory feedback messages for wins and achievements.""",
    },
    "banking": {
        "keywords": ["bank", "loan", "mortgage", "payment", "wallet", "budget", "expense", "accounting", "invoice"],
        "style": """Trustworthy banking/fintech look. Clean white and light-grey surfaces with a deep blue or teal brand colour,
generous spacing, card-based account summaries with large balance figures, clear currency formatting,
subtle shadows, and calm confirmation messages. Conservative and reassuring rather than flashy.""",
    },
    "ecommerce": {
        "keywords": ["shop", "store", "cart", "product", "order", "checkout", "ecommerce", "e-commerce", "catalog", "inventory"],
        "style": """Modern online-store look. Product cards in a grid with image placeholder, name, price and an 'Add to cart' button,
a prominent cart summary with item count and total, a bright accent colour for calls to action (orange or coral),
badges for discounts/stock status, and a clean checkout flow.""",
    },
    "healthcare": {
        "keywords": ["health", "patient", "doctor", "clinic", "hospital", "medical", "fitness", "wellness", "appointment"],
        "style": """Calm healthcare/wellness look. Soft mint, light blue and white palette, rounded cards, friendly icons,
high-contrast readable text with large font sizes (accessibility first), clear status chips (e.g. scheduled, completed),
and gentle progress indicators.""",
    },
    "education": {
        "keywords": ["learn", "course", "student", "teacher", "quiz", "lesson", "school", "education", "tutor"],
        "style": """Friendly education/learning look. Bright but soft colours (warm yellow, sky blue, green), rounded cards per lesson or course,
progress bars and completion badges, encouraging feedback messages, and a clear step-by-step layout.""",
    },
    "social": {
        "keywords": ["social", "chat", "message", "post", "feed", "friend", "community", "forum", "comment"],
        "style": """Social/community app look. Feed of rounded post cards with avatar placeholders, usernames and timestamps,
a vibrant gradient brand colour (purple to pink), like/comment action buttons, and a compact compose box at the top.""",
    },
    "productivity": {
        "keywords": ["task", "todo", "to-do", "project", "kanban", "note", "calendar", "schedule", "planner", "crm"],
        "style": """Minimal productivity/SaaS look. Neutral greys with a single accent colour, clean sans-serif typography,
kanban-style columns or tidy lists, status/priority tags in muted colours, and lots of whitespace.""",
    },
    "travel": {
        "keywords": ["travel", "hotel", "flight", "booking", "trip", "tour", "restaurant", "reservation"],
        "style": """Travel/booking look. Airy layout with ocean blue and sunset orange accents, search-bar style inputs at the top,
result cards with key details (dates, price, rating stars), and a clear booking summary panel.""",
    },
    "dashboard": {
        "keywords": ["analytics", "dashboard", "report", "metrics", "monitor", "kpi", "data"],
        "style": """Analytics dashboard look. Grid of KPI metric cards at the top, charts and tables below, dark or light neutral theme
with a restrained categorical palette, small muted labels and large numbers, and filter controls in a side or top bar.""",
    },
}

DEFAULT_STYLE = """Clean, modern, professional look: neutral palette with one accent colour,
card-based layout, clear headings, consistent spacing and readable typography."""


def select_ui_style(text: str) -> tuple[str, str]:
    """Return (style_name, style_description) for the domain that best matches the requirements."""
    lowered = text.lower()
    scores = {
        name: sum(lowered.count(keyword) for keyword in spec["keywords"])
        for name, spec in UI_STYLES.items()
    }
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "default", DEFAULT_STYLE
    return best, UI_STYLES[best]["style"]


def theme_requirements(text: str) -> str:
    """UI / theme instructions for the generated app, matched to the domain of the requirements."""
    style_name, style = select_ui_style(text)
    catalogue = "\n".join(f"- {name}: {spec['style'].splitlines()[0]}" for name, spec in UI_STYLES.items())
    return f"""UI / THEME REQUIREMENTS for the Gradio frontend:
The look and feel of the app must match the kind of product it is, so it feels like a real app in that domain
rather than a generic form. Detected domain: {style_name}.
Apply this style:
{style}
Implement the theme with a gr.themes theme plus custom CSS passed to demo.launch(theme=..., css=...) (Gradio 6), and use gr.HTML / gr.Markdown
for headers, metric cards, badges and colour-coded values where helpful. Keep it readable and functional.
READABILITY (mandatory): every piece of text must have strong contrast with the surface behind it (WCAG AA, 4.5:1).
- Never put dark text on a dark background or light text on a light background.
- If the style uses dark surfaces, set the colours on the Gradio theme itself, not only in CSS: call
  gr.themes.Base(...).set(...) with body_background_fill, body_text_color, block_background_fill, block_label_text_color,
  block_title_text_color, input_background_fill, button_secondary_text_color, table_even_background_fill and
  table_odd_background_fill, and set the same values on the *_dark variants so it looks the same in light and dark mode.
- Give custom HTML (headers, metric cards, tickers, section titles) an explicit text colour too.
- Every button, input and board/grid cell must have an explicit background, visible border and text colour,
  including empty cells, so the whole board or form is visible before the user interacts with it.
- elem_classes is applied to the component's own element (for gr.Button, the <button> itself): target it with
  `.my-class`, never `.my-class button`, or the styles silently do not apply.
- Pass only plain colour/hue arguments to the theme; do not pass a list of font-name strings as font= (it crashes launch()).
- Use only theme.set() names that exist in Gradio 6 (check inspect.signature(gr.themes.Base.set)); an unknown name such as
  input_text_color crashes launch(). Input text uses body_text_color.
For reference, the styles available for other domains are:
{catalogue}
"""
