from langchain_community.document_loaders import Docx2txtLoader
from langchain.text_splitter import CharacterTextSplitter
import configparser


# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key


loader = Docx2txtLoader("Resume1.docx")
pages = loader.load()

for i in range(len(pages)):
    pages[i].page_content = ' '.join(pages[i].page_content.split())

print(len(pages[0].page_content))
# print(pages[0].page_content)

char_splitter = CharacterTextSplitter(separator="", chunk_size=1000, chunk_overlap=0)
docs = char_splitter.split_documents(pages)

print(len(docs))

docs[0].page_content

print(len(docs[0].page_content))
