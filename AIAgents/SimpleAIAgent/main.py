from pydantic import BaseModel
import os
import sys

# langchain imports
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import AgentExecutor
from langchain.agents import create_openai_tools_agent

from tools import search_tool, wiki_tool, save_tool  # Import your tools here

# try to load .env if python-dotenv is installed; otherwise rely on environment
try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    # dotenv is optional; we'll still read from environment variables
    pass


class ResearchResponse(BaseModel):
    topic: str
    summary: str
    sources: list[str]
    tools_used: list[str]


def get_openai_key() -> str:
    """Return OPENAI_API_KEY from environment or exit with an instructive message."""
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        print(
            "OPENAI_API_KEY not set. Create a file named .env with OPENAI_API_KEY=your_key or set the environment variable. See README.md for details."
        )
        sys.exit(1)
    return key


def main():
    # ensure key exists before creating LLM client
    _ = get_openai_key()

    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    parser = PydanticOutputParser(pydantic_object=ResearchResponse)

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are a helpful research assistant that will help generate a research paper.
                Answer the user query and use necessary tools to get the information.
                Wrap the output in this format and nothing else: \n{format_instructions}

                
                """,
            ),
            ("placeholder", "{chat_history}"),
            ("human", "{query}"),
            ("placeholder", "{agent_scratchpad}"),
        ]
    ).partial(format_instructions=parser.get_format_instructions())

    tools = [search_tool, wiki_tool, save_tool]  # Add your tools here

    agent = create_openai_tools_agent(
        llm=llm,
        prompt=prompt,
        tools=tools,
    )

    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

    raw_response = agent_executor.invoke({"query": "Pakistan Demographics?"})

    print("Raw Response:")
    print(raw_response)
    print("------")

    try:
        structured_response = parser.parse(raw_response["output"])
        print("Structured Response:")
        print(structured_response)
    except Exception as e:
        print(f"Error extracting text: {e}")
        print(raw_response)


if __name__ == "__main__":
    main()
