from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

print("Creating Ollama LLM...")

model = OllamaLLM(model="llama3.2:1b")

print("Creating prompt...")

template = """
you are an expert in answering questions about a pizza restaurant.
here are some relevant reviews: {reviews}
here is the question to answer: {question}
"""

prompt = ChatPromptTemplate.from_template(template)

chain = prompt | model

result = chain.invoke(
    {"reviews": [], "question": "What is the best pizza on the menu?"}
)

print("Result:", result)
