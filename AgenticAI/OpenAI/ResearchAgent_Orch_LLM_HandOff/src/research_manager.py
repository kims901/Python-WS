from agents import Runner, trace, add_trace_processor
from aiagents.search_agent import make_search_agent
from aiagents.planner_agent import planner_agent
from aiagents.writer_agent import writer_agent
from aiagents.notification_agent import make_notification_agent
from aimcp.tavily_mcp import create_tavily_server
from aimcp.pushover_mcp import create_pushover_server
from aiagents.manager_agent import create_manager_agent
from tracer.tracers import LogTracer, finish_trace, make_trace_id, render_trace

import asyncio

add_trace_processor(LogTracer())


class ResearchManager:

    async def run(self, query: str):
        """Yield (trace HTML, status or report, complete, trace ID) updates."""
        trace_id = make_trace_id()
        with trace("Research trace", trace_id=trace_id):
            yield render_trace(trace_id), "Starting research...", False, trace_id

            async def execute_research():
                async with create_tavily_server() as tavily:
                    async with create_pushover_server() as pushover:
                        search_agent = make_search_agent(tavily)
                        notification_agent = make_notification_agent(pushover)

                        plannertool = planner_agent.as_tool(tool_name="planner_tool", tool_description="Given a user query, come up with a set of web searches")
                        searchtool = search_agent.as_tool(tool_name="search_tool", tool_description="Given a search term, you search the web for that term and produce a concise summary of the results")
                        writertool = writer_agent.as_tool(tool_name="writer_tool", tool_description="writing a cohesive report for a research query")
                        notificationtool = notification_agent.as_tool(
                            tool_name="notification_tool",
                            tool_description="Send a notification that the completed research report is ready.",
                        )

                        tools = [plannertool, searchtool, writertool]
                        handoffs = [notification_agent]
                        manager_agent = create_manager_agent(tools, handoffs)

                        return await Runner.run(manager_agent, query)

            task = asyncio.create_task(execute_research())
            try:
                while not task.done():
                    yield render_trace(trace_id), "Research in progress...", False, trace_id
                    await asyncio.wait({task}, timeout=0.4)
            finally:
                if not task.done():
                    task.cancel()
                    try:
                        await task
                    except BaseException:
                        pass

            try:
                report = task.result()
            except Exception as exc:
                finish_trace(trace_id)
                yield render_trace(trace_id), f"Research failed: {exc}", True, trace_id
                return

            finish_trace(trace_id)
            yield render_trace(trace_id), report.final_output, True, trace_id


