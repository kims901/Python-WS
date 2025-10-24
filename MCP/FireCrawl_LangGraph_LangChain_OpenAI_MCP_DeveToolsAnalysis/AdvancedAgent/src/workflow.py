from typing import Dict, Any
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from .models import CompanyAnalysis, CompanyInfo, ResearchState
from .firecrawl_v001 import FireCrawlService
from .prompts import DeveloperToolsPrompts


class Workflow:
    def __init__(self):
        self.firecrawl_service = FireCrawlService()
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.1)
        self.prompts = DeveloperToolsPrompts()
        self.workflow = self.build_workflow()

    def build_workflow(self) -> StateGraph:
        graph = StateGraph(ResearchState)

        graph.add_node(
            "extract_tool_step",
            self._extract_tool_step,
        )

        graph.add_node(
            "research_step",
            self._research_step,
        )

        graph.add_node(
            "analyze_step",
            self._analyze_step,
        )

        graph.set_entry_point("extract_tool_step")

        graph.add_edge(
            "extract_tool_step",
            "research_step",
        )

        graph.add_edge(
            "research_step",
            "analyze_step",
        )

        graph.add_edge(
            "analyze_step",
            END,
        )

        return graph.compile()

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
            return {"extracted_tools": tool_names}
        except Exception as e:
            print(f"Error during tool extraction: {e}")
            return {"extracted_tools": []}

    def _analyze_company_content(
        self, company_name: str, content: str
    ) -> CompanyAnalysis:
        structured_llm = self.llm.with_structured_output(CompanyAnalysis)
        messages = [
            SystemMessage(content=self.prompts.TOOL_ANALYSIS_SYSTEM),
            HumanMessage(
                content=self.prompts.tool_analysis_user(
                    company_name=company_name, content=content
                )
            ),
        ]

        try:
            response = structured_llm.invoke(messages)
            analysis: CompanyAnalysis = response.value
            print(f"Analysis for {company_name}: {analysis}")
            return analysis
        except Exception as e:
            print(f"Error during company analysis for {company_name}: {e}")
            return CompanyAnalysis(
                pricing_model="Unknown",
                is_open_source=None,
                tech_stack=[],
                description="",
                api_available=None,
                language_support=[],
                integration_capabilities=[],
            )

    def _research_step(self, state: ResearchState) -> Dict[str, Any]:
        extracted_tools = getattr(state, "extracted_tools", [])

        if not extracted_tools:
            print("No tools extracted to research.")
            search_results = self.firecrawl_service.search_companies(
                f"{state.query}", limit=4
            )
            tool_names = [
                result.get("metadata", {}).get("title", "Unknown Tool")
                for result in search_results.data
            ]
        else:
            tool_names = extracted_tools[:4]

        print(f"Researching tools: {' '.join(tool_names)}")
        companies = []

        for tool_name in tool_names:
            print(f"Researching tool: {tool_name}")
            search_results = self.firecrawl_service.search_companies(
                f"{tool_name} official website", limit=1
            )

            if search_results.data:
                result = search_results.data[0]
                url = result.get("url", "")

                company = CompanyInfo(
                    name=tool_name,
                    website=url,
                    description=result.get("markdown", "")[:300],
                )

                if url:
                    print(f"Scraping content from: {url}")
                    scraped_content = self.firecrawl_service.scrape_company_page(url)
                    if scraped_content:
                        content = scraped_content.markdown
                        analysis = self._analyze_company_content(
                            company_name=company.name,
                            content=content,
                        )
                        company.description = analysis.description
                        company.pricing_model = analysis.pricing_model
                        company.is_open_source = analysis.is_open_source
                        company.tech_stack = analysis.tech_stack
                        company.api_available = analysis.api_available
                        company.language_support = analysis.language_support
                        company.integration_capabilities = (
                            analysis.integration_capabilities
                        )
                companies.append(company)

        return {"companies": companies}

    def _analyze_step(self, state: ResearchState) -> Dict[str, Any]:
        company_data = ", ".join([company.json() for company in state.companies])

        messages = [
            SystemMessage(content=self.prompts.RECOMMENDATIONS_SYSTEM),
            HumanMessage(
                content=self.prompts.recommendations_user(
                    query=state.query, company_data=company_data
                )
            ),
        ]

        try:
            response = self.llm.invoke(messages)
            analysis = response.content.strip()
            print(f"Analysis: {analysis}")
            return {"analysis": analysis}
        except Exception as e:
            print(f"Error during analysis generation: {e}")
            return {"analysis": "Error generating analysis."}

    def run(self, query: str) -> ResearchState:
        initial_state = ResearchState(query=query)
        final_state = self.workflow.invoke(initial_state)
        return ResearchState(**final_state)
