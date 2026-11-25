# import os
# from tavily import TavilyClient
# from agents import function_tool

# tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

# @function_tool
# def web_search(query: str) -> str:
#     """Search the web and return relevant content."""
#     res = tavily.search(query=query, max_results=5)
#     return "\n\n".join(f"{r['title']}\n{r['url']}\n{r['content']}" for r in res["results"])

