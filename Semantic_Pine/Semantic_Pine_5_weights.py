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
csv_path = "course_section_desc.csv"
encodings_to_try = ["utf-8", "cp1252", "latin-1"]
files = None
# try:
#     for enc in encodings_to_try:
#         try:
#             files = pd.read_csv(csv_path, encoding=enc)
#             print(f"Read '{csv_path}' with encoding: {enc}")
#             break
#         except UnicodeDecodeError:
#             # try the next encoding
#             continue
#     if files is None:
#         # final fallback: replace malformed bytes so we still load the file
#         files = pd.read_csv(csv_path, encoding="utf-8", errors="replace")
#         print(f"Read '{csv_path}' with fallback (utf-8, errors=replace)")
# except FileNotFoundError:
#     raise FileNotFoundError(
#         f"CSV file not found: {csv_path} - ensure it exists in the project root"
#     )

# files["unique_id"] = (
#     files["course_id"].astype(str) + "-" + files["section_id"].astype(str)
# )

# files["metadata"] = files.apply(
#     lambda row: {
#         "course_name": row["course_name"],
#         "section_name": row["section_name"],
#         "section_desc": row["section_desc"],
#     },
#     axis=1,
# )
model = SentenceTransformer('multi-qa-distilbert-cos-v1')

# # Define weights for different text components
# weight_course_name = 5
# weight_section_name = 3
# weight_section_description = 2
# weight_other = 1  # For other components like course technology and course description

# def create_embeddings(row):
#     # Encode individual components
#     emb_course_name = model.encode(row['course_name'], show_progress_bar=False) * weight_course_name
#     emb_section_name = model.encode(row['section_name'], show_progress_bar=False) * weight_section_name
#     emb_section_description = model.encode(row['section_desc'], show_progress_bar=False) * weight_section_description
#     emb_course_tech = model.encode(row['course_tech'], show_progress_bar=False) * weight_other
#     emb_course_desc = model.encode(row['course_desc'], show_progress_bar=False) * weight_other

#     # Combine embeddings by averaging them
#     combined_embedding = (emb_course_name + emb_section_name + emb_section_description + emb_course_tech + emb_course_desc) / (weight_course_name + weight_section_name + weight_section_description + 2 * weight_other)
#     return combined_embedding



# files["embedding"] = files.apply(create_embeddings, axis=1)




pc = pinecone.Pinecone(api_key=pinecone_api_key, environment="us-west1-gcp")


index_name = "course-index-weighted"
# dimension = 768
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

index = pc.Index(index_name)


# vectors_to_upsert = [
#     (row["unique_id"], row["embedding"].tolist(), row["metadata"])
#     for index, row in files.iterrows()
# ]

# index.upsert(vectors=vectors_to_upsert)

# print("Data upserted in pincone index....")


query = "Machine"

query_embedding = model.encode(query, show_progress_bar=False).tolist()

query_results = index.query(vector=[query_embedding], top_k=12, include_metadata=True)

# print(query_results)

score_threshold = 0.3

for match in query_results["matches"]:
    if match["score"] >= score_threshold:
        course_details = match.get("metadata", {})
        course_name = course_details.get("course_name", "N/A")
        section_name = course_details.get("section_name", "N/A")
        section_desc = course_details.get("section_desc", "N/A")

        print(f"Matched item Id: {match['id']}, score: {match['score']}")
        print(f"Course: {course_name} \nSection: {section_name} \nDesc: {section_desc}")
