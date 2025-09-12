from langchain_community.document_loaders import Docx2txtLoader
from langchain.text_splitter import MarkdownHeaderTextSplitter
import configparser
from langchain_text_splitters import CharacterTextSplitter
from langchain_openai.embeddings import OpenAIEmbeddings
import numpy as np

# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key


loader = Docx2txtLoader("Resume1.docx")
pages = loader.load()

print(f"Number of pages loaded: {len(pages)}")

# for i in range(len(pages)):
#     pages[i].page_content = " ".join(pages[i].page_content.split())

md_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[
        ("#", "Resume"),
        ("##", "ResumeSection"),
        ("###", "ProjectSection"),
    ],
)

pages_md_split = md_splitter.split_text(pages[0].page_content)

print(f"Number of pages after markdown split: {len(pages_md_split)}")

# for i in range(len(pages_md_split)):
#     pages_md_split[i].page_content = " ".join(pages_md_split[i].page_content.split())


char_splitter = CharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=20,
    separator="",
)

pages_char_split = char_splitter.split_documents(pages_md_split)

print(f"Number of pages after character split: {len(pages_char_split)}")

# print(pages_char_split)

embeddings = OpenAIEmbeddings(model="text-embedding-ada-002", openai_api_key=api_key)

vector5 = embeddings.embed_query(pages_char_split[0].page_content)
vector6 = embeddings.embed_query(pages_char_split[6].page_content)
vector7 = embeddings.embed_query(pages_char_split[7].page_content)

print(len(vector5))
print(len(vector6))
print(len(vector7))

print(np.dot(vector5, vector6))  # Example of using the vectors
print(np.dot(vector6, vector7))  # Example of using the vectors
print(np.dot(vector5, vector7))  # Example of using the vectors

print(np.linalg.norm(vector5))
print(np.linalg.norm(vector6))
print(np.linalg.norm(vector7))
