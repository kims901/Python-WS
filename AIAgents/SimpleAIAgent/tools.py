from langchain_community.tools import WikipediaQueryRun
from langchain_community.tools.ddg_search import DuckDuckGoSearchRun
from langchain.tools import Tool
from langchain_community.utilities.wikipedia import WikipediaAPIWrapper
from datetime import datetime

search = DuckDuckGoSearchRun()
search_tool = Tool(
    name="DuckDuckGoSearch",
    func=search.run,
    description="Search the web for information.",
)


api_wrapper = WikipediaAPIWrapper(top_k_results=5, doc_content_chars_max=100)
wiki_tool = WikipediaQueryRun(api_wrapper=api_wrapper, name="WikipediaQueryRun")


def save_text_to_file(text: str, filename: str = "research_output.txt"):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    formatted_text = f"----Research Output ---- \nTimeStamp: {timestamp}\n{text}\n\n"
    """Saves the given text to a file."""
    with open(filename, "a", encoding="utf-8") as file:
        file.write(formatted_text)

    return f"Data Successfully saved to {filename}"


save_tool = Tool(
    name="SaveResearchOutput",
    func=save_text_to_file,
    description="Saves the structured research output to a file.",
)
