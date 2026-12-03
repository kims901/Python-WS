from agents import Agent, ModelSettings
from dotenv import load_dotenv
import os

load_dotenv(override=True)
MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "gpt-5.4-mini")

INSTRUCTIONS = """
You are a research assistant. Given a search term, you search the web for that term and
produce a concise summary of the results. The summary must be 2-3 paragraphs and less than 300 words.
Capture the main points and be succinct. Reply only with the summary.
"""


def make_search_agent(tavily_server) -> Agent:
    return Agent(
        name="Search agent",
        instructions=INSTRUCTIONS,
        mcp_servers=[tavily_server],
        model=MODEL_NAME,
        model_settings=ModelSettings(tool_choice="required"),
    )
