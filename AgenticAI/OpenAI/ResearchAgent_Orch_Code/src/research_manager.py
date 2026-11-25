from agents import Runner, trace, gen_trace_id
from aiagents.search_agent import make_search_agent
from aiagents.planner_agent import planner_agent, WebSearchItem, WebSearchPlan
from aiagents.writer_agent import writer_agent, ReportData
from aiagents.notification_agent import make_notification_agent
from aimcp.tavily_mcp import create_tavily_server 
from aimcp.pushover_mcp import create_pushover_server

import asyncio

class ResearchManager:

    async def run(self, query: str):
        """ Run the deep research process, yielding the status updates and the final report"""
        trace_id = gen_trace_id()
        with trace("Research trace", trace_id=trace_id):
            async with create_tavily_server() as tavily:
                async with create_pushover_server() as pushover:
                    search_agent = make_search_agent(tavily)   
                    notification_agent = make_notification_agent(pushover)

                    yield f"Starting research. Trace: https://platform.openai.com/traces/trace?trace_id={trace_id}"
                    search_plan = await self.plan_searches(query)
                    yield f"Searches planned, starting {len(search_plan.searches)} searches..."     
                    search_results = await self.perform_searches(search_plan, search_agent)
                    yield "Searches complete, writing report..."
                    report = await self.write_report(query, search_results)
                    yield "Report written, sending notification..."
                    await self.send_notification(report, notification_agent)
                    yield "Notification sent, research complete"
                    yield report.markdown_report

    async def plan_searches(self, query: str) -> WebSearchPlan:
        """ Plan the searches to perform for the query """
        result = await Runner.run(planner_agent, f"Query: {query}")
        return result.final_output

    async def perform_searches(self, search_plan: WebSearchPlan, search_agent) -> list[str]:
        """ Perform the searches to perform for the query """
        tasks = [self.search(item, search_agent) for item in search_plan.searches]
        return [task for task in await asyncio.gather(*tasks) if task is not None]

    async def search(self, item: WebSearchItem, search_agent) -> str | None:
        """ Perform a search for the query """
        input_message = f"Search term: {item.query}\nReason for searching: {item.reason}"
        result = await Runner.run(search_agent, input_message)
        return result.final_output

    async def write_report(self, query: str, search_results: list[str]) -> ReportData:
        """ Write the report for the query """
        input_message = f"Original query: {query}\nSummarized search results: {search_results}"
        result = await Runner.run(writer_agent, input_message)
        return result.final_output
    
    async def send_notification(self, report: ReportData, notification_agent) -> None:
        await Runner.run(notification_agent, report.markdown_report)