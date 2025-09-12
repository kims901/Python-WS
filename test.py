import configparser
from openai import OpenAI
from transformers import pipeline


# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
print(f"API Key: {api_key}")
client = OpenAI(api_key=api_key)

# response = client.responses.create(
#     model="gpt-4.1-nano",
#     input="what is godzilla.",
#     max_output_tokens=50,
#     temperature=0.7,
#     top_p=1.0,
# )

# print(response.output_text)





oracle = pipeline(model="facebook/bart-large-mnli")
print(oracle(
    "I have a problem with my iphone that needs to be resolved asap!!",
    candidate_labels=["urgent", "not urgent", "phone", "tablet", "computer"],
))

print(oracle(
    "I have a problem with my iphone that needs to be resolved asap!!",
    candidate_labels=["english", "german"],
))

print("Hello, World from Test py!")
