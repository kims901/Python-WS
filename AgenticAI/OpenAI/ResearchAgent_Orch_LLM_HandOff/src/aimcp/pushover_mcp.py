import os
from agents.mcp import MCPServerStdio, MCPServerStdioParams


def create_pushover_server() -> MCPServerStdio:
    params: MCPServerStdioParams = {
        "command": "npx",
        "args": ["-y", "pushover-mcp@2.0.0"],
        "env": {
            "PUSHOVER_TOKEN": os.environ["PUSHOVER_TOKEN"],
            "PUSHOVER_USER": os.environ["PUSHOVER_USER"],
        },
    }
    return MCPServerStdio(name="pushover", params=params, client_session_timeout_seconds=60)