from langchain_openai.chat_models import ChatOpenAI
import configparser
from langchain.prompts import PromptTemplate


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

TEMPLATE = """
System:
{description}

Human:
Could you tell me five cities in {country}?
"""

prompt_template = PromptTemplate.from_template(TEMPLATE)

prompt_values = prompt_template.invoke(
    {
        "description": "You are a helpful assistant that provides information about cities.",
        "country": "Pakistan",
    }
)

print(prompt_values.text.strip())

response = chat.invoke(prompt_values)

print(response.content)

# message_s = SystemMessage(content="you are Marv that answers questions sarcastically.")
# message_h = HumanMessage(content="What is the capital of France?")


# response = chat.invoke([message_s, message_h])

# print(response.content)
