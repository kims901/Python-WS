#!/usr/bin/env python
import sys
import warnings
from datetime import datetime

import engineering_team.patch  # noqa: F401 — applies CrewAI MCP monkey-patch on import
from engineering_team.crew import EngineeringTeam
from .tools.sandbox_tools import reset_sandbox

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

requirements = """
A simple account management system for a trading simulation platform.
The system should allow users to create an account, deposit funds, and withdraw funds.
The system should allow users to record that they have bought or sold shares, providing a quantity.
The system should calculate the total value of the user's portfolio, and the profit or loss from the initial deposit.
The system should be able to report the holdings of the user at any point in time.
The system should be able to report the profit or loss of the user at any point in time.
The system should be able to list the transactions that the user has made over time.
The system should prevent the user from withdrawing funds that would leave them with a negative balance, or
 from buying more shares than they can afford, or selling shares that they don't have.
 The system has access to a function get_share_price(symbol) which returns the current price of a share, and includes a test implementation that returns fixed prices for AAPL, TSLA, GOOGL.
"""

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


AUTH_REQUIREMENTS = """
USER ACCOUNT & LOGIN REQUIREMENTS:
The app must support multiple users, each with their own login.
Backend:
- A user/auth manager that lets a new user sign up with a username and password (plus any profile fields the domain needs).
- Usernames must be unique (case-insensitive); reject empty usernames and passwords shorter than 6 characters.
- Store passwords only as salted hashes using the standard library (hashlib.pbkdf2_hmac with a random salt from os.urandom / secrets); never store or return plain-text passwords.
- A login function that verifies the username and password and returns the user's id, raising a clear error on a wrong username or password.
- Every user owns their own data (for example their account, balance, holdings and transactions); one user must never see or change another user's data.
- Keep all data in memory (no database needed).
Frontend:
- The app opens on a Login / Sign Up screen: a Sign Up tab to create an account and a Log In tab to sign in with it.
- After signing up, the user can immediately log in with the new username and password.
- After login, hide the login screen and show the main app, with a header showing the logged-in username and a Log Out button.
- Track the logged-in user with gr.State so every action applies to that user only; Log Out clears the state and returns to the login screen.
- Show clear success and error messages for sign up, login and logout.
"""


def build_requirements(text: str) -> str:
    """Append login/user-account and UI theming instructions, matched to the app's domain, to the requirements."""
    style_name, style = select_ui_style(text)
    catalogue = "\n".join(f"- {name}: {spec['style'].splitlines()[0]}" for name, spec in UI_STYLES.items())
    return f"""{text}
{AUTH_REQUIREMENTS}
UI / THEME REQUIREMENTS for the Gradio frontend:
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


def run():
    """
    Run the crew.
    """
    inputs = {
        'requirements': build_requirements(requirements),
    }

    try:
        reset_sandbox()
        EngineeringTeam().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "topic": "AI LLMs",
        'current_year': str(datetime.now().year)
    }
    try:
        EngineeringTeam().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        EngineeringTeam().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "topic": "AI LLMs",
        "current_year": str(datetime.now().year)
    }

    try:
        EngineeringTeam().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "topic": "",
        "current_year": ""
    }

    try:
        result = EngineeringTeam().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
