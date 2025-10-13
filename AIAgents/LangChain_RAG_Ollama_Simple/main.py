from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from vector import retriever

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


reviews_list = []


while True:
    question = input("Enter your question (or 'exit' to quit): ")
    if question.lower() == "exit":
        break

    reviews_list = retriever.invoke(question)

    result = chain.invoke({"reviews": reviews_list, "question": question})
    print("Result:", result)
    print("-" * 40)
