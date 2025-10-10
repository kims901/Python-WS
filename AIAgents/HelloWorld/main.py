from pydantic import BaseModel
from langchain_openai import ChatOpenAI

# from langchain_anthropic import ChatAnthropic
from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import AgentExecutor
from langchain.agents import create_openai_tools_agent

load_dotenv()


class ResearchResponse(BaseModel):
    topic: str
    summary: str
    sources: list[str]
    tools_used: list[str]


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


agent = create_openai_tools_agent(
    llm=llm,
    prompt=prompt,
    tools=[],  # Add your tools here
)


agent_executor = AgentExecutor(agent=agent, tools=[], verbose=True)

raw_response = agent_executor.invoke({"query": "what is the capital of Pakistan?"})

# print(raw_response)

try:
    structured_response = parser.parse(raw_response["output"])
    print("Structured Response:")
    print(structured_response)
except Exception as e:
    print(f"Error extracting text: {e}")
    print(raw_response)
