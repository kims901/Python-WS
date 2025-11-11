from ast import arg, arguments
import asyncio
from email import message
from inspect import AGEN_CLOSED
import json
from contextlib import AsyncExitStack
from optparse import Option
from tkinter import N
from typing import Any, Dict, List, Optional, final
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent

from httpx import Client
from httpx._transports.default import ResponseStream
from mcp.client import auth
import nest_asyncio
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI
from mcp.client.streamable_http import streamablehttp_client


nest_asyncio.apply()

load_dotenv()

class MCPOpenAIClient:
    
    def __init__(self, model: str = "gpt-4o"):

        self.session : Optional(ClientSession) = None
        self.tools: Optional[Any] = None
        self.exit_stack = AsyncExitStack()
        self.openai_client = AsyncOpenAI()
        self.model = model
        self.stdio: Optional[Any] = None
        self.write: Optional[Any] = None
    
    async def connect_to_server(self, server_script_path: str = "MCPServer/server.py"):
        """Connect to an MCP Server"""
       

        # Enter the streamablehttp_client context to get the streams
        read_stream, write_stream, get_session_id = await self.exit_stack.enter_async_context(
            streamablehttp_client("http://localhost:8098/mcp")
        )
        
        # Enter the ClientSession context using the streams
        self.session = await self.exit_stack.enter_async_context(
            ClientSession(read_stream, write_stream)
        )
        
        await self.session.initialize()

        print("Available tools:")

        self.tools = await load_mcp_tools(self.session)
        
        for tool in self.tools:
            print(f" - {tool.name}: {tool.description}")

    async def get_mcp_tools(self) -> List[Dict[str, Any]]:
        return self.tools

        

    async def process_query(self, query: str) -> str:

        tools = await self.get_mcp_tools()
        agent = create_react_agent(model = self.model, 
                            tools = self.tools)
        
        messages = [
            {
                "role": "user", "content": query
            }
        ]


        response = await agent.ainvoke({"messages": messages})

        ai_message = response["messages"][-1].content

        print(f"\nAgent: {ai_message}")

        return ai_message

    
    async def cleanup(self):
        await self.exit_stack.aclose()


async def main():
    client = MCPOpenAIClient()

    await client.connect_to_server("server.py")

    query = "What is directed graph?"

    response = await client.process_query(query)
    print(f"Response: {response}")
    
    await client.cleanup()


if __name__ == "__main__":
    asyncio.run(main())

