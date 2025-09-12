import configparser
from langchain_openai.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough
from langchain_core.runnables import RunnableParallel
from langchain_core.output_parsers import StrOutputParser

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

retreiver = vectorstore.as_retriever(
    search_type="mmr", search_kwargs={"k": 3, "lamda_mult": 0.7}
)

question = "what is Mortgage Servicing Rights?"


TEMPLATE = """
Answer the following question:
{question}

Use the following pieces of context to answer the question. 
If you don't know the answer, just say that you don't know. Don't try to make up an answer.
{context}

At the end of the response, specify the name of the ResumeSection this context is taken from in the format
Resources: "ResumeSectionFromWhichContextWasTaken"
where ResumeSectionFromWhichContextWasTaken is the name of the section from which the context was taken.
"""


prompt_template = PromptTemplate.from_template(TEMPLATE)


chat = ChatOpenAI(
    model="gpt-3.5-turbo",
    seed=365,
    max_tokens=1000,
    openai_api_key=api_key,
)

chain = (
    {"context": retreiver, "question": RunnablePassthrough()}
    | prompt_template
    | chat
    | StrOutputParser()
)


print(chain.invoke(question))
