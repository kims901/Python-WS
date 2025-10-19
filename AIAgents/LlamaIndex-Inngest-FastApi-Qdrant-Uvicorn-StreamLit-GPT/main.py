import logging
from fastapi import FastAPI
import inngest
import inngest.fast_api
from inngest.experimental import ai
from dotenv import load_dotenv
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

# Configure logging for better debugging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

inngest_client = inngest.Inngest(
    app_id=os.getenv("INNGEST_APP_ID"),
    logger=logging.getLogger("uvicorn"),
    is_production=not os.getenv("INNGEST_DEV_MODE"),
    serializer=inngest.PydanticSerializer(),
)


@inngest_client.create_function(
    fn_id="RAG: Inngest PDF",
    retries=0,
    trigger=inngest.TriggerEvent(event="rag/ingest_pdf"),
)
async def rag_ingest_pdf(ctx: inngest.Context):
    logger.info(f"Starting PDF ingestion for event: {ctx.event.data}")

    def _load(ctx: inngest.Context) -> RAGChunkAndSrc:
        pdf_path = ctx.event.data.get("pdf_path")
        source_id = ctx.event.data.get("source_id", pdf_path)
        logger.info(f"Loading PDF from: {pdf_path}")

        if not pdf_path:
            raise ValueError("pdf_path is required in event data")

        chunks = load_and_split_pdf(pdf_path)
        logger.info(f"Loaded {len(chunks)} chunks from PDF")

        return RAGChunkAndSrc(chunk=chunks, source_id=source_id)

    def _upsert(chunks_and_src: RAGChunkAndSrc) -> RAGUpsertResult:
        chunks = chunks_and_src.chunk
        source_id = chunks_and_src.source_id
        logger.info(f"Embedding {len(chunks)} chunks")

        vecs = embed_texts(chunks)
        logger.info(f"Generated {len(vecs)} embeddings")

        ids = [
            str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{source_id}:{i}"))
            for i in range(len(chunks))
        ]
        payload = [{"text": chunks[i], "source": source_id} for i in range(len(chunks))]

        logger.info(f"Upserting {len(ids)} vectors to database")
        db = QdrantStorage()
        db.upsert(ids=ids, vector=vecs, payload=payload)
        logger.info("Successfully upserted vectors to database")

        return RAGUpsertResult(ingested=len(chunks))

    chunks_and_src = await ctx.step.run(
        "Load and Split PDF", lambda: _load(ctx), output_type=RAGChunkAndSrc
    )

    upsert_result = await ctx.step.run(
        "Upsert Vector DB",
        lambda: _upsert(chunks_and_src),
        output_type=RAGUpsertResult,
    )

    logger.info(f"PDF ingestion completed. Ingested {upsert_result.ingested} chunks")
    return upsert_result.model_dump()


app = FastAPI()

inngest.fast_api.serve(app, inngest_client, functions=[rag_ingest_pdf])
