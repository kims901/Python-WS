from agents import Runner, tool, trace, gen_trace_id
from aiagents.search_agent import make_search_agent
from aiagents.planner_agent import planner_agent, WebSearchItem, WebSearchPlan
from aiagents.writer_agent import writer_agent, ReportData
from aiagents.notification_agent import make_notification_agent, capture_notification, notification_outputs
from aimcp.tavily_mcp import create_tavily_server 
from aimcp.pushover_mcp import create_pushover_server
from aiagents.manager_agent import create_manager_agent

import asyncio

class ResearchManager:

    async def run(self, query: str):
        """ Run the deep research process with LLM Orchestration as Tools, yielding the status updates and the final report"""
        trace_id = gen_trace_id()
        with trace("Research trace", trace_id=trace_id):
            async with create_tavily_server() as tavily:
                async with create_pushover_server() as pushover:
                    yield f"Starting research. Trace: https://platform.openai.com/traces/trace?trace_id={trace_id}"

                    search_agent = make_search_agent(tavily)   
                    notification_agent = make_notification_agent(pushover)

                    plannertool = planner_agent.as_tool(tool_name="planner_tool", tool_description="Given a user query, come up with a set of web searches")
                    searchtool = search_agent.as_tool(tool_name="search_tool", tool_description="Given a search term, you search the web for that term and produce a concise summary of the results")
                    writertool = writer_agent.as_tool(tool_name="writer_tool", tool_description="writing a cohesive report for a research query")
                    # notificationtool = notification_agent.as_tool(tool_name="Notification_tool", tool_description="send an pushover notification", custom_output_extractor=capture_notification)

                    tools = [plannertool, searchtool, writertool] #, notificationtool]
                    handoffs = [notification_agent]
                    manager_agent = create_manager_agent(tools, handoffs)

                    report = await Runner.run(manager_agent, query)

                    if notification_outputs:
                        yield f"Notification: {notification_outputs[-1]}"
                    else:
                        yield "Notification tool was not called"
                    yield report.final_output

                 