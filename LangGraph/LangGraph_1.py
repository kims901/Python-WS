import configparser
from langgraph.graph import START, END, StateGraph
from typing_extensions import TypedDict
from langchain_openai.chat_models import ChatOpenAI
from langchain_core.messages import HumanMessage, BaseMessage
from langchain_core.runnables import Runnable
from collections.abc import Sequence


# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key


class State(TypedDict):
    messages: Sequence[BaseMessage]


state = State(messages=[HumanMessage(content="Can you tell me a joke?")])

# state["messages"][0].pretty_print()

chat = ChatOpenAI(
    model_name="gpt-3.5-turbo",
    temperature=1,
    max_tokens=1000,
    api_key=api_key,
)

# response = chat.invoke(state["messages"])

# response.pretty_print()


def chatbot(state: State) -> State:
    """A simple chatbot that responds to user messages."""
    response = chat.invoke(state["messages"])
    state["messages"].append(response)
    return state


chatbot(state)

for i in state["messages"]:
    i.pretty_print()
