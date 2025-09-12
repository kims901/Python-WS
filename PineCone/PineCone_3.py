import configparser
import pinecone
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer
from datasets import load_dataset

# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
pinecone_api_key = config.get("API", "pinecone_api_key", fallback="API_KEY_NOT_FOUND")

pc = pinecone.Pinecone(api_key=pinecone_api_key, environment="us-west1-gcp")

print("Loaded...Start")
fw = load_dataset("HuggingFaceFW/fineweb", name="sample-10BT", split="train", streaming = True)

print("Loaded...End")

print(fw.features.get("text"))

model = SentenceTransformer("all-MiniLM-L6-v2")

index_name = "text"
dimension = model.get_sentence_embedding_dimension(),
metric = "cosine"

if index_name in [index.name for index in pc.list_indexes()]:
    pc.delete_index(index_name)
    print(f"{index_name} succesfully deleted")
else:
    print(f"{index_name} not in the index list")

pc.create_index(
    name=index_name,
    dimension=dimension[0],
    metric=metric,
    spec=ServerlessSpec(cloud="aws", region="us-east-1"),
)

index = pc.Index(name = index_name)

subset_size = 2000

vectors_to_upsert = []

for i, item in enumerate(fw):
    if i >= subset_size:
        break
    
    text = item['text']
    unique_id = str(item['id'])
    language = item['language']

    embedding =  model.encode(text, show_progress_bar=False).tolist()

    metadata = {'language': language}

    vectors_to_upsert.append((unique_id, embedding, metadata))

batch_size = 500

for i in range(0, len(vectors_to_upsert), batch_size):
    batch = vectors_to_upsert[i:i + batch_size]
    index.upsert(vectors=batch)

print("Subset of data upserted to pinecode index.")
