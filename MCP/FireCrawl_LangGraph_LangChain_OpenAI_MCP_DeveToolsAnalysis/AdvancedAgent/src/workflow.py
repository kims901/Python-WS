from typing import Dict, Any
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from .models import CompanyAnalysis, CompanyInfo, ResearchState
from .firecrawl_v001 import FireCrawlService
from .prompts import DeveloperToolsPrompts


class Workflow:
    def __init__(self, firecrawl_service: FireCrawlService, llm: ChatOpenAI):
        self.firecrawl_service = firecrawl_service
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.1)
        self.prompts = DeveloperToolsPrompts()
        self.workflow = self.build_workflow()

    def build_workflow(self) -> StateGraph:
        pass

    def _extract_tool_step(self, state: ResearchState) -> Dict[str, Any]:
        print(f"Finding articles about developer tools... {state.query}")

        article_query = f"{state.query} developer tools comparison best alternatives"
        search_results = self.firecrawl_service.search_companies(article_query, limit=2)

        all_content = ""
        for result in search_results.data:
            url = result.get("url", "")
            if url:
                print(f"Scraping content from: {url}")
                scraped_content = self.firecrawl_service.scrape_company_page(url)
                if scraped_content:
                    all_content += scraped_content.markdown[:15000] + "\n\n"

        messages = [
            SystemMessage(content=self.prompts.TOOL_EXTRACTION_SYSTEM),
            HumanMessage(
                content=self.prompts.tool_extraction_user(
                    query=state.query, content=all_content
                )
            ),
        ]

        try:
            response = self.llm.invoke(messages)
            tool_names = response.content.strip().split("\n")
            tool_names = [name.strip() for name in tool_names if name.strip()]
            print(f"Extracted tools: {tool_names}")
            return {"tool_names": tool_names}
        except Exception as e:
            print(f"Error during tool extraction: {e}")
            return {"tool_names": []}
