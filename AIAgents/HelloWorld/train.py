from pydantic import BaseModel
from langchain_openai import ChatOpenAI
# from langchain_anthropic import ChatAnthropic
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

# llm = ChatAnthropic(model="claude-2", temperature=0)


response = llm.predict("Hello, my name is John and I live in California. What is my name and where do I live?")

print(response)