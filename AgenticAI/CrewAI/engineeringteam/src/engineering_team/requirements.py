"""Default requirements and the extra instructions added to every build's requirements."""
from engineering_team.styles import theme_requirements

requirements = """
Trading simulation platform: account management

Accounts
- Users can create an account, deposit funds and withdraw funds.
- A withdrawal that would leave a negative balance is rejected.

Trading
- Users record that they bought or sold shares of a symbol, with a quantity.
- A purchase the user cannot afford, or a sale of shares they do not hold, is rejected.
- Share prices come from get_share_price(symbol), which returns the current price.
  Include a test implementation that returns fixed prices for AAPL, TSLA and GOOGL.

Reporting
- The total value of the user's portfolio.
- The profit or loss relative to the initial deposit, at any point in time.
- The user's holdings at any point in time.
- A list of all transactions the user has made over time.
"""

AUTH_REQUIREMENTS = """
USER REQUIREMENTS (username only — no sign up, no passwords):
The app supports multiple users, identified only by a username. There is no account creation and no password.
Backend:
- A simple user manager that returns the user for a username, creating that user automatically the first time
  the username is used.
- Usernames are trimmed and case-insensitive ("Alice" and "alice " are the same user); reject an empty username.
- Every user owns their own data (for example their account, balance, holdings and transactions); one user must never
  see or change another user's data.
- Do not ask for, store or check passwords. Keep all data in memory (no database needed).
Frontend:
- The app opens on a simple screen with a single "Username" field and a "Continue" button. No sign up, no password.
- After continuing, hide that screen and show the main app, with a header showing the username and a "Switch user" button.
- Entering a username used before brings back that user's data.
- Track the current user with gr.State so every action applies to that user only; "Switch user" clears the state and
  returns to the username screen.
- Show a clear error message for an empty username.
"""


def build_requirements(text: str) -> str:
    """Append username-only user handling and UI theming instructions, matched to the app's domain, to the requirements."""
    return f"""{text}
{AUTH_REQUIREMENTS}
{theme_requirements(text)}"""
