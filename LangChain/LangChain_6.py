from langchain_openai.chat_models import ChatOpenAI
import configparser
from langchain.schema import HumanMessage
from langchain.output_parsers import CommaSeparatedListOutputParser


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
message_h = HumanMessage(content=f"""What are the five cities of France?
                         

                         {CommaSeparatedListOutputParser().get_format_instructions()}

                         """)


response = chat.invoke([message_h])

print(response.content)

list_output_parser = CommaSeparatedListOutputParser()
parsed_response = list_output_parser.parse(response.content)
print(parsed_response)  # This will print the parsed list of cities
