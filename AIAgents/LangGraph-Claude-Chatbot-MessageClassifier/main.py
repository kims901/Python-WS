from dotenv import load_dotenv
from typing import Annotated, Literal
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


load_dotenv()


class MessageClassifier(BaseModel):
    message_type: Literal["emotional", "logical"] = Field(
        ..., description="Classify the message as either 'emotional' or 'logical'."
    )


llm = init_chat_model("anthropic:claude-3-5-sonnet-latest")


class State(TypedDict):
    messages: Annotated[list, add_messages]
    message_type: str | None


def classify_message(state: State) -> State:
    last_message = state["messages"][-1]["content"]

    classifier_llm = llm.with_structured_output(MessageClassifier)

    result = classifier_llm.invoke(
        [
            {
                "role": "system",
                "content": (
                    "You are a message classifier. Classify the following message as either 'emotional' or 'logical'."
                ),
            },
            {
                "role": "user",
                "content": last_message,
            },
        ]
    )
    return {
        "messages": state["messages"],
        "message_type": result.message_type,
    }


def router(state: State) -> State:
    message_type = state.get("message_type", "emotional")

    if message_type == "emotional":
        return {"next": "therapist"}

    return {"next": "logical"}


def therapist_agent(state: State) -> State:
    pass


def logical_agent(state: State) -> State:
    pass


graph_builder = StateGraph(State)

print("Initializing chat model...")
