import configparser
from langchain_openai.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key


embeddings = OpenAIEmbeddings(model="text-embedding-ada-002", openai_api_key=api_key)


vectorstore = Chroma(
    persist_directory="./chroma_db",
    embedding_function=embeddings,
)

print(len(vectorstore.get()["documents"]))

retreiver = vectorstore.as_retriever(
    search_type="mmr", search_kwargs={"k": 3, "lamda_mult": 0.7}
)

question = "what is Mortgage Servicing Rights?"


retrieved_docs = retreiver.invoke(question)

for i in retrieved_docs:
    print(i.page_content)
    print("-----")
    print(i.metadata)
    print("++++++++")
