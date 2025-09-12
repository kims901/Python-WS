import configparser
from langgraph.graph import START, END, StateGraph
from typing_extensions import TypedDict
from langchain_openai.chat_models import ChatOpenAI
from langchain_core.messages import HumanMessage, BaseMessage
from collections.abc import Sequence
from typing import Literal

# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key


class State(TypedDict):
    messages: Sequence[BaseMessage]


# state = State(messages=[HumanMessage(content="Can you tell me a joke?")])

# state["messages"][0].pretty_print()

chat = ChatOpenAI(
    model_name="gpt-3.5-turbo",
    temperature=1,
    max_tokens=1000,
    api_key=api_key,
)

# response = chat.invoke(state["messages"])

# response.pretty_print()


def ask_question(state: State) -> State:
    print("what is your question?")

    return State(messages=[HumanMessage(input())])


def ask_another_question(state: State) -> State:
    print("would you like to ask another question? y/n")

    return State(messages=[HumanMessage(input())])


def chatbot(state: State) -> State:
    print("Chatbot is running...")

    response = chat.invoke(state["messages"])
    response.pretty_print()
    return State(messages=[response])


def routing_function(state: State) -> Literal["ask_question", "__end__"]:
    if state["messages"][0].content == "y":
        return "ask_question"
    else:
        return "__end__"


# chatbot(state)

# for i in state["messages"]:
#     i.pretty_print()


graph = StateGraph(State)
graph.add_node("ask_question", ask_question)
graph.add_node("chatbot", chatbot)
graph.add_node("ask_another_question", ask_another_question)


graph.add_edge(START, "ask_question")
graph.add_edge("ask_question", "chatbot")
graph.add_edge("chatbot", "ask_another_question")
graph.add_conditional_edges(source="ask_another_question", path=routing_function)

graph_compiled = graph.compile()

graph_compiled.invoke(State(messages=[]))
