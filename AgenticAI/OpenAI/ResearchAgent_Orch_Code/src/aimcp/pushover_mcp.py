import os
from dotenv import load_dotenv
from agents.mcp import MCPServerStdio, MCPServerStdioParams

# load_dotenv(override=True)

def create_pushover_server() -> MCPServerStdio:
    params: MCPServerStdioParams = {
        "command": "npx",
        "args": ["-y", "pushover-mcp@latest"],
        "env": {
            "PUSHOVER_TOKEN": os.environ["PUSHOVER_TOKEN"],
            "PUSHOVER_USER": os.environ["PUSHOVER_USER"],
        },
    }
    return MCPServerStdio(name="pushover", params=params, client_session_timeout_seconds=60)