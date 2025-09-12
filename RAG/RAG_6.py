from langchain_community.document_loaders import Docx2txtLoader
from langchain.text_splitter import MarkdownHeaderTextSplitter
import configparser
from langchain_text_splitters import CharacterTextSplitter
from langchain_openai.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key


loader = Docx2txtLoader("Resume1.docx")
pages = loader.load()

print(f"Number of pages loaded: {len(pages)}")


md_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[
        ("#", "Resume"),
        ("##", "ResumeSection"),
        ("###", "ProjectSection"),
    ],
)

pages_md_split = md_splitter.split_text(pages[0].page_content)

print(f"Number of pages after markdown split: {len(pages_md_split)}")

for i in range(len(pages_md_split)):
    pages_md_split[i].page_content = " ".join(pages_md_split[i].page_content.split())


char_splitter = CharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=20,
    separator="",
)

pages_char_split = char_splitter.split_documents(pages_md_split)

print(f"Number of pages after character split: {len(pages_char_split)}")


embeddings = OpenAIEmbeddings(model="text-embedding-ada-002", openai_api_key=api_key)


vectorstore = Chroma.from_documents(
    documents=pages_char_split,
    embedding=embeddings,
    persist_directory="./chroma_db",
)

vectorstore_from_directory = Chroma(
    persist_directory="./chroma_db",
    embedding_function=embeddings,
)


print((vectorstore_from_directory.get()))
