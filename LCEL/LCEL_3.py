from langchain_openai.chat_models import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import CommaSeparatedListOutputParser
import configparser


# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key

list_instructions = CommaSeparatedListOutputParser().get_format_instructions()

chat_template = ChatPromptTemplate.from_messages(
    [
        ("human", "What are the five cities of {country} ?\n\n" + list_instructions),
    ]
)

chat = ChatOpenAI(
    api_key=api_key,
    model_name="gpt-4.1-nano",
    temperature=0,
    max_tokens=50,
)

list_output_parser = CommaSeparatedListOutputParser()

# chat_template_result = chat_template.invoke(
#     {
#         "country": "France",
#     }
# )


# res = list_output_parser.invoke(chat_result)

chain = chat_template | chat | list_output_parser

chain_result = chain.batch(
    [
        {"country": "Pakistan"},
        {"country": "France"},
        {"country": "Germany"},
    ]
)

print(chain_result)  # This will print the parsed list of cities
