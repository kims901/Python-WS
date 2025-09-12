from langchain_openai.chat_models import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel
import configparser


# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key


chat_template_city = ChatPromptTemplate.from_template(
    """What are the five cities of {country}?
    
    Please list the city names only.
    """
)

chat_template_landmark = ChatPromptTemplate.from_template(
    """What are the five landmarks of {country}?
    
    Please list the land mark names only.
    """
)

chat_template_time = ChatPromptTemplate.from_template(
    """ Consider the cities and landmarks provided, what is the best time to visit 
    each {cities} and {landmarks}?"""
)

chat = ChatOpenAI(
    api_key=api_key,
    model_name="gpt-4.1-nano",
    temperature=0,
    max_tokens=500,
)

string_output_parser = StrOutputParser()

chain_city = chat_template_city | chat | string_output_parser

chain_landmark = chat_template_landmark | chat | string_output_parser


chain_time = (
    RunnableParallel({"cities": chain_city, "landmarks": chain_landmark})
    | chat_template_time
    | chat
    | string_output_parser
)

chain_time.get_graph().print_ascii()

print(chain_time.invoke({"country": "Pakistan"}))