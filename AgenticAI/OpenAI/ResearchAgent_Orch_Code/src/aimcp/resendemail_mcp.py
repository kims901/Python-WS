# import os
# from dotenv import load_dotenv
# from agents.mcp import MCPServerStdio, MCPServerStdioParams

# load_dotenv(override=True)

# def create_resend_server() -> MCPServerStdio:
#     params: MCPServerStdioParams = {
#         "command": "npx",
#         "args": ["-y", "resend-mcp"],   # confirm the exact package name in Resend's MCP docs
#         "env": {
#             "RESEND_API_KEY": os.environ["RESEND_API_KEY"],
#             "SENDER_EMAIL_ADDRESS": os.environ["EMAIL_ADDRESS"],
#             "REPLY_TO_EMAIL_ADDRESSES": os.environ["EMAIL_ADDRESS"],
#         },
#     }
#     return MCPServerStdio(name="resend", params=params, client_session_timeout_seconds=60)