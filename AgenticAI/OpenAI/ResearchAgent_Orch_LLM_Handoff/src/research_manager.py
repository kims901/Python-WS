from agents import Runner, trace, add_trace_processor
from research_agents.search import make_search_agent
from research_agents.planner import planner_agent
from research_agents.writer import ReportData, writer_agent
from research_agents.notification import make_notification_agent
from mcp_servers.tavily import create_tavily_server
from mcp_servers.pushover import create_pushover_server
from research_agents.manager import create_manager_agent
from tracing.log_tracer import LogTracer, finish_trace, make_trace_id, render_trace

import asyncio

add_trace_processor(LogTracer())


class ResearchManager:

    async def run(self, query: str):
        """Yield (trace HTML, status or report, complete, trace ID) updates."""
        trace_id = make_trace_id()
        with trace("Research trace", trace_id=trace_id):
            yield render_trace(trace_id), "Starting research...", False, trace_id

            # After the handoff, the run's final output belongs to the Notification agent,
            # so the report is captured here when writer_tool returns.
            captured: list[ReportData] = []

            async def capture_report(run_result) -> str:
                report_data = run_result.final_output_as(ReportData)
                captured.append(report_data)
                return report_data.markdown_report

            async def execute_research():
                async with create_tavily_server() as tavily:
                    async with create_pushover_server() as pushover:
                        search_agent = make_search_agent(tavily)
                        notification_agent = make_notification_agent(pushover)

                        plannertool = planner_agent.as_tool(tool_name="planner_tool", tool_description="Given a user query, come up with a set of web searches")
                        searchtool = search_agent.as_tool(tool_name="search_tool", tool_description="Given a search term, you search the web for that term and produce a concise summary of the results")
                        writertool = writer_agent.as_tool(
                            tool_name="writer_tool",
                            tool_description="writing a cohesive report for a research query",
                            custom_output_extractor=capture_report,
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
                task.result()
                if not captured:
                    raise RuntimeError("the writer agent did not produce a report")
            except Exception as exc:
                finish_trace(trace_id)
                yield render_trace(trace_id), f"Research failed: {exc}", True, trace_id
                return

            finish_trace(trace_id)
            yield render_trace(trace_id), captured[-1].markdown_report, True, trace_id


