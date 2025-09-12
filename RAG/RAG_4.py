from langchain_community.document_loaders import Docx2txtLoader
from langchain.text_splitter import MarkdownHeaderTextSplitter
import configparser


# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
api_key = config.get("API", "api_key", fallback="API_KEY_NOT_FOUND")
# openai.api_key = api_key


loader = Docx2txtLoader("DataScience.docx")
pages = loader.load()


md_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[("#", "Course Title"), ("##", "Lecture Title")],
)

pages_md_split = md_splitter.split_text(pages[0].page_content)

print(pages_md_split)
