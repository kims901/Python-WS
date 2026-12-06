"""Default requirements and the extra instructions added to every build's requirements."""
from engineering_team.styles import theme_requirements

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
