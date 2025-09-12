from langchain_community.document_loaders import Docx2txtLoader
import copy
import configparser


# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key

load_doc = Docx2txtLoader("Resume1.docx")

pages_doc = load_doc.load()

pages_doc_cut = copy.deepcopy(pages_doc)  # Create a deep copy of the loaded pages


for i in pages_doc_cut:
    i.page_content = ' '.join(i.page_content.split())

print(pages_doc_cut[0].page_content)

