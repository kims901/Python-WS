import logging
from fastapi import FastAPI
import inngest
import inngest.fast_api
from inngest.experimental import ai
from dotenv import load_dotenv
import asyncio
import uuid
import os
import datetime
from vector_db import QdrantStorage
from data_loader import load_and_split_pdf, embed_texts
from custom_types import (
    RAGQueryResult,
    RAGSearchResult,
    RAGUpsertResult,
    RAGChunkAndSrc,
)

load_dotenv()

inngest_client = inngest.Inngest(
    app_id=os.getenv("INGGEST_APP_ID"),
    logger=logging.getLogger("uvicorn"),
    is_production=not os.getenv("INGGEST_DEV_MODE"),
    serializer=inngest.PydanticSerializer(),
)


async def main():
    result = await inngest_client.send(
        events=[
            inngest.Event(
                name="rag/ingest_pdf",
                data={
                    "pdf_path": "pdfs/Graph.pdf",
                },
            )
        ]
    )
    print("Event sent, result:", result)


if __name__ == "__main__":
    asyncio.run(main())
