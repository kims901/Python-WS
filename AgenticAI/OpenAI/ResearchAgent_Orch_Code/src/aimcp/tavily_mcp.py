import os
from dotenv import load_dotenv
from agents.mcp import MCPServerStdio, MCPServerStdioParams

# load_dotenv(override=True)

def create_tavily_server() -> MCPServerStdio:
    params: MCPServerStdioParams = {
        "command": "npx",
        "args": ["-y", "tavily-mcp@latest"],
        "env": {"TAVILY_API_KEY": os.environ["TAVILY_API_KEY"]},
    }
    return MCPServerStdio(
        name="tavily",
        params=params,
        cache_tools_list=True,
        client_session_timeout_seconds=60,
    )