from src.firecrawl_v001 import FireCrawlService
from langchain_openai import ChatOpenAI
from src.workflow import Workflow  # Changed from relative to absolute import
from src.models import ResearchState

firecrawl_service = FireCrawlService()


workflow = Workflow(firecrawl_service, ChatOpenAI())
workflow._extract_tool_step(
    ResearchState(query="ingress")
)  # Example method call to test
