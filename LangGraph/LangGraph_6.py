import configparser
from langgraph.graph import START, END, StateGraph, MessagesState
from langchain_openai.chat_models import ChatOpenAI
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    SystemMessage,
    RemoveMessage,
)
from typing import Literal
from langgraph.checkpoint.memory import InMemorySaver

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


class State(MessagesState):
    summary: str


def ask_question(state: State) -> State:
    question = "what is your question?"
    print(question)
    return State(messages=[AIMessage(question), HumanMessage(input())])


def chatbot(state: State) -> State:
    print("Chatbot is running...")

    system_message = f"""
            Here's the quick summary of the conversation so far:
            {state.get("summary", "")}

            Keep in mind  as your answer the next question is based on the previous conversation.
            """

    response = chat.invoke([SystemMessage(system_message)] + state["messages"])
    response.pretty_print()
    return State(messages=[response])

def summarize_conversation(state: State) -> State:
    conversation_text = "\n".join(
        [f"{msg.type}: {msg.content}" for msg in state["messages"]]
    )

    summarize_conv = f'''
        Update the ongoing summary of the conversation based on the new messages.
        Buils upon the previous summary rather than repeating it so that the result 
        reflects the most recent context and developments in the conversation.
        
        Previous Summary:
        {state.get('summary', '')}
        
        New Conversation:
        {conversation_text}
        '''

    summary_response = chat.invoke([HumanMessage(summarize_conv)])
    remove_messages = [RemoveMessage(id=i.id) for i in state["messages"][:]]
    return State(messages=remove_messages, summary=summary_response.content)


graph = StateGraph(State)
graph.add_node("ask_question", ask_question)
graph.add_node("chatbot", chatbot)
graph.add_node("summarize_conversation", summarize_conversation)


graph.add_edge(START, "ask_question")
graph.add_edge("ask_question", "chatbot")
graph.add_edge("chatbot", "summarize_conversation")
graph.add_edge("summarize_conversation", END)

checkpoint = InMemorySaver()
graph_compiled = graph.compile(checkpoint)

config1 = {"configurable" : {"thread_id": "1"}}

config2 = {"configurable" : {"thread_id": "2"}}


graph_compiled.invoke(State(messages=[]), config1)
graph_compiled.invoke(State(messages=[]), config2)

graph_compiled.invoke(State(messages=[]), config1)
graph_compiled.invoke(State(messages=[]), config2)