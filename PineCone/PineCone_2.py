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

# index_name = "first-index"
# dimension = 3
# metric = "cosine"

# if index_name in [index.name for index in pc.list_indexes()]:
#     pc.delete_index(index_name)
#     print(f"{index_name} succesfully deleted")
# else:
#     print(f"{index_name} not in the index list")

# pc.create_index(
#     name=index_name,
#     dimension=dimension,
#     metric=metric,
#     spec=ServerlessSpec(cloud="aws", region="us-east-1"),
# )


# print(pc.list_indexes())
