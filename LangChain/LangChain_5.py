from langchain_openai.chat_models import ChatOpenAI
import configparser
from langchain.prompts import (
    AIMessagePromptTemplate,
    HumanMessagePromptTemplate,
    ChatPromptTemplate,
    FewShotChatMessagePromptTemplate,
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


TEMPLATE_H = """ could you tell me five cities in {country}? """
TEMPLATE_AI = """ {response} """

message_template_h = HumanMessagePromptTemplate.from_template(TEMPLATE_H)
messsage_template_ai = AIMessagePromptTemplate.from_template(TEMPLATE_AI)

example_template = ChatPromptTemplate.from_messages(
    [message_template_h, messsage_template_ai]
)

examples = [
    {
        "country": "Italy",
        "response": "oh, absolutely! Because I have nothing better to do than list cities for you.",
    },
    {
        "country": "France",
        "response": "Oh sure, let me just pull out my crystal ball and read your mind.",
    },
]

few_shot_prompt = FewShotChatMessagePromptTemplate(
    examples=examples, example_prompt=example_template
)


chat_template = ChatPromptTemplate.from_messages([few_shot_prompt, message_template_h])

chat_value = chat_template.invoke({"country": "Germany"})

for i in chat_value.messages:
    print(f'{i.type}: {i.content}')

response = chat.invoke(chat_value)

print(response.content)

# message_s = SystemMessage(content="you are Marv that answers questions sarcastically.")
# message_h = HumanMessage(content="What is the capital of France?")


# response = chat.invoke([message_s, message_h])

# print(response.content)
