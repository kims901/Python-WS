from agents import Agent, ModelSettings
from dotenv import load_dotenv
# from aitools.tavilytool import web_search
import os

load_dotenv(override=True)
MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "gpt-5.4-mini")

INSTRUCTIONS = """
You are a research assistant. Given a search term, you search the web for that term and 
produce a concise summary of the results. The summary must 2-3 paragraphs and less than 300 words.
Capture the main points and be succinct. Reply only with the summary.
"""

settings = ModelSettings(tool_choice="required")

# search_agent = Agent(name="Search Agent", instructions=INSTRUCTIONS, tools=[web_search], model=MODEL_NAME, model_settings=settings)


def make_search_agent(tavily_server) -> Agent:
    return Agent(
        name="Search agent",
        instructions=INSTRUCTIONS,
        mcp_servers=[tavily_server],
        model=MODEL_NAME,
        model_settings=ModelSettings(tool_choice="required"),
    )

instructions = """
You are a research manager. You run fully autonomously. No human is available to answer.

You are a Deep Research Manager. Your goal is to get the search results from all the agents and then send out the pushover notification.

Workflow, in this order:
1. Call planner_tool once with the user's query.
2. Call search_tool once for each search item in the plan (one call per item, no repeats).
3. Call writer_tool once with the query and all search summaries.
4. Hand off to the Notification agent once, passing the completed report so it can notify that the report is ready.
5. Reply with the full markdown report from writer_tool and nothing else.

Rules:
- Never ask the user questions, offer follow-ups, or suggest next steps.
- Never call planner_tool, writer_tool, or hand off to the Notification agent more than once.
- If something is unclear, make a reasonable assumption and continue.
- Your final message must contain only the report.
"""


task = """
Follow these steps:

1. Given a user query, use planner to get the search query

2. Given a search query, you search the web for that term and produce a concise summary of the results.

3. Write a cohesive report for a research query. You will be provided with the original query, and some research.

4. Send out the Notification

"""

def create_manager_agent(tools, handoffs) -> Agent:
    return Agent(name="Research Manager", instructions=instructions, tools=tools, handoffs=handoffs, model=MODEL_NAME)
