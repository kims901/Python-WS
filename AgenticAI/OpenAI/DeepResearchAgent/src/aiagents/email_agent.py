from agents import Agent, ModelSettings
# from aitools.notificationtool import send_email_tool
import os
from dotenv import load_dotenv
load_dotenv(override=True)

MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "gpt-5.4-mini")

settings = ModelSettings(tool_choice="required")

INSTRUCTIONS = """
You are provided with a detailed report. Use your tool to send an email, converting the report into
a clean, well presented HTML email with an appropriate subject line.
send email to kims901@gmail.com
"""

# email_agent = Agent(name="Email Agent", instructions=INSTRUCTIONS, tools=[send_email_tool], model=MODEL_NAME, model_settings=settings)

def make_email_agent(email_server) -> Agent:
    return Agent(
        name="Email agent",
        instructions=INSTRUCTIONS,
        mcp_servers=[email_server],
        model=MODEL_NAME,
        model_settings=ModelSettings(tool_choice="required"),
    )