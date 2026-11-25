from agents import Agent, ModelSettings
import os
from dotenv import load_dotenv
load_dotenv(override=True)

MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "gpt-5.4-mini")

settings = ModelSettings(tool_choice="required")

INSTRUCTIONS = """
You are provided with a detailed report. Use your tool to send an pushover notification, converting the report into
a clean, well presented pushover title with an appropriate subject line.
"""


def make_notification_agent(notificationserver) -> Agent:
    return Agent(
        name="Notification agent",
        instructions=INSTRUCTIONS,
        mcp_servers=[notificationserver],
        model=MODEL_NAME,
        model_settings=ModelSettings(tool_choice="required"),
    )


notification_outputs: list[str] = []

async def capture_notification(run_result) -> str:
    text = str(run_result.final_output)
    notification_outputs.append(text)
    return text   # this is still what the manager LLM sees
