from mcp import ClientSession, StdioServerParameters, stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import asyncio
import os

load_dotenv()

model = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    openai_api_key=os.getenv("OPENAI_API_KEY"),
)

server_params = StdioServerParameters(
    command="npx",
    env={"FIRECRAWL_API_KEY": os.getenv("FIRECRAWL_API_KEY")},
    args=["firecrawl-mcp"],
)


async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)

            agent = create_react_agent(
                model=model,
                tools=tools,
            )

            messages = [
                {
                    "role": "system",
                    "content": "You are a helpful assistant that can scrape websites, crawl pages, and extract data using Firecrawl tools. Think step by step and use the appropriate tools to help the user.",
                }
            ]

            print("Available Tools - ", *[tool.name for tool in tools], sep="\n- ")
            print("-" * 40)
            print("Agent initialized successfully.")

            while True:
                user_input = input("\nUser: ")
                if user_input.lower() in {"exit", "quit"}:
                    print("Exiting...")
                    break

                messages.append({"role": "user", "content": user_input})

                response = await agent.ainvoke({"messages": messages})

                ai_message = response["messages"][-1].content

                print(f"\nAgent: {ai_message}")
                messages.append({"role": "assistant", "content": ai_message})


if __name__ == "__main__":
    asyncio.run(main())
