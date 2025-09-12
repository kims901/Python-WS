import configparser
import pandas as pd
import pinecone
from pinecone import ServerlessSpec
from sentence_transformers import SentenceTransformer

# Read configuration from config.ini
config = configparser.ConfigParser()
config.read("config.ini")

# Print the API key from the config file
pinecone_api_key = config.get("API", "pinecone_api_key", fallback="API_KEY_NOT_FOUND")

# Robust CSV reader: "ANSI" is not a valid Python codec name. On Windows
# "ANSI" usually means code page 1252 (cp1252). Try several encodings and
# fall back to a tolerant read if necessary.
csv_path = "course_descriptions.csv"
encodings_to_try = ["utf-8", "cp1252", "latin-1"]
files = None
try:
    for enc in encodings_to_try:
        try:
            files = pd.read_csv(csv_path, encoding=enc)
            print(f"Read '{csv_path}' with encoding: {enc}")
            break
        except UnicodeDecodeError:
            # try the next encoding
            continue
    if files is None:
        # final fallback: replace malformed bytes so we still load the file
        files = pd.read_csv(csv_path, encoding="utf-8", errors="replace")
        print(f"Read '{csv_path}' with fallback (utf-8, errors=replace)")
except FileNotFoundError:
    raise FileNotFoundError(
        f"CSV file not found: {csv_path} - ensure it exists in the project root"
    )


def create_course_desc(row):
    return f"""The course name is {row["course_name"]}, the slug is {row["course_slug"]}
            the technology is {row["course_technology"]} and the course topic us {row["course_topic"]}"""


pd.set_option("display.max_rows", 106)

files["course_desc_new"] = files.apply(create_course_desc, axis=1)

# print(files["course_desc_new"])


pc = pinecone.Pinecone(api_key=pinecone_api_key, environment="us-west1-gcp")


index_name = "text"
dimension = 384
metric = "cosine"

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

index = pc.Index(index_name)

model = SentenceTransformer("all-MiniLM-L6-v2")


# def create_embedding(row):
#     combined_text = " ".join(
#         str(row[field])
#         for field in [
#             "course_description",
#             "course_desc_new",
#             "course_description_short",
#         ]
#     )
#     embedding = model.encode(combined_text, show_progress_bar=False)
#     return embedding


# files["embedding"] = files.apply(create_embedding, axis=1)

# vectors_to_upsert = [
#     (str(row["course_name"]), row["embedding"].tolist()) for _, row in files.iterrows()
# ]

# index.upsert(vectors=vectors_to_upsert)

# print("Data upserted in pincone index....")


query = "Machine"

query_embedding = model.encode(query, show_progress_bar=False).tolist()

query_results = index.query(vector=[query_embedding], top_k=12, include_values=True)

# print(query_results)

for match in query_results["matches"]:
    print(f"Matched item Id: {match['id']}, score: {match['score']}")
