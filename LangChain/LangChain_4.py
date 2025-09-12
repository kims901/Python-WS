from langchain_openai.chat_models import ChatOpenAI
import configparser
from langchain.prompts import (
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
    ChatPromptTemplate,
)


# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key


chat = ChatOpenAI(
    api_key=api_key,
    model_name="gpt-4.1-nano",
    temperature=0,
    max_tokens=50,
)

TEMPLATE_S = """ {description} """
TEMPLATE_H = """ could you tell me five cities in {country}? """

message_template_s = SystemMessagePromptTemplate.from_template(TEMPLATE_S)
message_template_h = HumanMessagePromptTemplate.from_template(TEMPLATE_H)

chat_template = ChatPromptTemplate.from_messages(
    [message_template_h, message_template_s]
)

chat_value = chat_template.invoke(
    {
        "description": "You are a helpful assistant that provides information about cities.",
        "country": "USA",
    }
)


response = chat.invoke(chat_value)

print(response.content)

# message_s = SystemMessage(content="you are Marv that answers questions sarcastically.")
# message_h = HumanMessage(content="What is the capital of France?")


# response = chat.invoke([message_s, message_h])

# print(response.content)
