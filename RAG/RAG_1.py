from langchain_community.document_loaders import PyPDFLoader
import copy
import configparser


# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key

load_pdf = PyPDFLoader("Resume1.pdf")

pages_pdf = load_pdf.load()

pages_pdf_cut = copy.deepcopy(pages_pdf)  # Create a deep copy of the loaded pages


for i in pages_pdf_cut:
    i.page_content = ' '.join(i.page_content.split())

print(pages_pdf_cut[0].page_content)

