import openai
import configparser

# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
#openai.api_key = api_key



client = openai.OpenAI(api_key=api_key)


completion = client.chat.completions.create(
    model="gpt-4.1-nano",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is Godzilla?"}
    ],
    max_tokens=300,
    temperature=0.7,
    top_p=1.0,
    stream=True
)

print(completion)

for i in completion:
   print(i.choices[0].delta.content, end = "")