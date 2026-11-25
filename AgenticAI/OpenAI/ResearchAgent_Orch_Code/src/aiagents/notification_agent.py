from agents import Agent, ModelSettings
# from aitools.notificationtool import send_email_tool
import os
from dotenv import load_dotenv
load_dotenv(override=True)

MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "gpt-5.4-mini")

settings = ModelSettings(tool_choice="required")

INSTRUCTIONS = """
You are provided with a detailed report. Use your tool to send an pushover notification, converting the report into
a clean, well presented pushover title with an appropriate subject line.
"""

# email_agent = Agent(name="Email Agent", instructions=INSTRUCTIONS, tools=[send_email_tool], model=MODEL_NAME, model_settings=settings)

def make_notification_agent(notificationserver) -> Agent:
    return Agent(
        name="Email agent",
        instructions=INSTRUCTIONS,
        mcp_servers=[notificationserver],
        model=MODEL_NAME,
        model_settings=ModelSettings(tool_choice="required"),
    )