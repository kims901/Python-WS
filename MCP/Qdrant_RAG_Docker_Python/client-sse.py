import asyncio
import nest_asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client

nest_asyncio.apply()

"""
Make sure to run an SSE server before executing this client code.
MCP server is configured to use SSE transport.

to run the server, you can use the following command:
uv run server.py
"""


async def main():
    async with sse_client("http://localhost:8098/sse") as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            tool_result = await session.list_tools()
            print("Available tools:")
            for tool in tool_result.tools:
                print(f" - {tool.name}: {tool.description}")

            result = await session.call_tool("hello", {"name": "World"})
            print("Tool 'hello' result:", result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
