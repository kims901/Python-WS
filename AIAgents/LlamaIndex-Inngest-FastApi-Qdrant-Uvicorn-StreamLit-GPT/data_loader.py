import os
from openai import OpenAI
from llama_index.readers.file import PDFReader
from llama_index.core.node_parsers import SentenceSplitter
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

EMBEDDING_MODEL = "text-embedding-3-large"
EMBEDDING_MODEL_DIMENSION = 3072

splitter = SentenceSplitter(chunk_size=1000, chunk_overlap=200)


def load_and_split_pdf(file_path: str):
    reader = PDFReader()
    documents = reader.load_data(file_path=file_path)
    texts = [doc.text for doc in documents if getattr(doc, "text", None)]
    chunks = []

    for t in texts:
        documents = splitter.split_text(t)
        chunks.extend(documents)

    return chunks


def embed_texts(texts: list[str]):
    response = client.embeddings.create(
        input=texts,
        model=EMBEDDING_MODEL,
    )
    embeddings = [data.embedding for data in response.data]
    return embeddings
