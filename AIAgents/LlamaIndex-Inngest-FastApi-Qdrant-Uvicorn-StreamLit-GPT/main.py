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

inngest_client = inngest.Inngest(
    app_id=os.getenv("INGGEST_APP_ID"),
    logger=logging.getLogger("uvicorn"),
    is_production=not os.getenv("INGGEST_DEV_MODE"),
    serializer=inngest.PydanticSerializer(),
)


@inngest_client.create_function(
    fn_id="RAG: Inngest PDF", trigger=inngest.TriggerEvent(event="rag/ingest_pdf")
)
async def rag_ingest_pdf(ctx: inngest.Context):
    def _load(ctx: inngest.Context) -> RAGChunkAndSrc:
        pdf_path = ctx.event.data.get("pdf_path")
        source_id = ctx.event.data.get("source_id", pdf_path)
        if not pdf_path:
            raise ValueError("pdf_path is required in event data")
        chunks = load_and_split_pdf(pdf_path)
        return RAGChunkAndSrc(chunk=chunks, source_id=source_id)

    def _upsert(chunks_and_src: RAGChunkAndSrc) -> RAGUpsertResult:
        chunks = chunks_and_src.chunk
        source_id = chunks_and_src.source_id
        vecs = embed_texts(chunks)
        ids = [
            str(uuid.uuid5(uuid.NAMESPACE_DOCUMENT, f"{source_id}:{i}"))
            for i in range(len(chunks))
        ]
        payload = [{"text": chunks[i], "source": source_id} for i in range(len(chunks))]
        db = QdrantStorage()
        db.upsert(ids=ids, vector=vecs, payload=payload)
        return RAGUpsertResult(ingested=len(chunks))

    chunks_and_src = await ctx.step.run(
        "Load and Split PDF", lambda: _load(ctx), output_type=RAGChunkAndSrc
    )
    upsert_result = await ctx.step.run(
        "Upsert to Vector DB",
        lambda: _upsert(chunks_and_src),
        output_type=RAGUpsertResult,
    )
    return upsert_result.model_dump()


app = FastAPI()

inngest.fast_api.serve(app, inngest_client, functions=[rag_ingest_pdf])
