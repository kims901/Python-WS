import configparser
from langgraph.graph import START, StateGraph, MessagesState
from langchain_openai.chat_models import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from typing import Literal

# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")

chat = ChatOpenAI(
    model_name="gpt-3.5-turbo",
    temperature=1,
    max_tokens=1000,
    api_key=api_key,
)


def ask_question(state: MessagesState) -> MessagesState:
    question = "what is your question?"
    print(question)
    return MessagesState(messages=[AIMessage(question), HumanMessage(input())])

def chatbot(state: MessagesState) -> MessagesState:
    print("Chatbot is running...")
    response = chat.invoke(state["messages"])
    response.pretty_print()
    return MessagesState(messages=[response])


def ask_another_question(state: MessagesState) -> MessagesState:
    question = "would you like to ask another question? y/n"
    print(question)
    return MessagesState(messages=[AIMessage(question), HumanMessage(input())])

def routing_function(state: MessagesState) -> Literal["ask_question", "__end__"]:
    if state["messages"][-1].content == "y":
        return "ask_question"
    else:
        return "__end__"


graph = StateGraph(MessagesState)
graph.add_node("ask_question", ask_question)
graph.add_node("chatbot", chatbot)
graph.add_node("ask_another_question", ask_another_question)


graph.add_edge(START, "ask_question")
graph.add_edge("ask_question", "chatbot")
graph.add_edge("chatbot", "ask_another_question")
graph.add_conditional_edges(source="ask_another_question", path=routing_function)

graph_compiled = graph.compile()

graph_compiled.invoke(MessagesState(messages=[]))
