from agents import Agent, ModelSettings
from dotenv import load_dotenv
import os

load_dotenv(override=True)
MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "gpt-5.4-mini")

INSTRUCTIONS = """
You are provided with a detailed report. Use your tool to send a Pushover notification, converting the report into
a clean, well-presented Pushover title with an appropriate subject line. After sending it, reply with one short
sentence confirming the notification was sent.
"""


def make_notification_agent(notification_server) -> Agent:
    return Agent(
        name="Notification agent",
        instructions=INSTRUCTIONS,
        mcp_servers=[notification_server],
        model=MODEL_NAME,
        model_settings=ModelSettings(tool_choice="required"),
    )
