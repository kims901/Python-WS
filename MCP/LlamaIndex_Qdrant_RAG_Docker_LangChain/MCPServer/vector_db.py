from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct


class QdrantStorage:
    def __init__(
        self,
        url: str = "http://localhost:6333",
        collection_name: str = "docs",
        dimension: int = 3072,
    ):
        self.client = QdrantClient(url, timeout=20)
        self.collection = collection_name
        self.dimension = dimension
        self._ensure_collection()

    def _ensure_collection(self):
        try:
            # Try to get the collection - this will raise an exception if it doesn't exist
            self.client.get_collection(self.collection)
        except Exception:
            # Collection doesn't exist, create it
            self.client.create_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(
                    size=self.dimension, distance=Distance.COSINE
                ),
            )

    def upsert(self, ids: list[str], vector: list[float], payload: list[dict]):
        points = [
            PointStruct(id=ids[i], vector=vector[i], payload=payload[i])
            for i in range(len(ids))
        ]
        self.client.upsert(collection_name=self.collection, points=points)

    def search(self, query_vector: list[float], top_k: int = 5):
        results = self.client.search(
            collection_name=self.collection,
            query_vector=query_vector,
            with_payload=True,
            limit=top_k,
        )
        contexts = []
        sources = set()

        for result in results:
            payload = result.payload or {}
            contexts.append(payload.get("text", ""))
            sources.add(payload.get("source", ""))

        return {"contexts": contexts, "sources": list(sources)}
