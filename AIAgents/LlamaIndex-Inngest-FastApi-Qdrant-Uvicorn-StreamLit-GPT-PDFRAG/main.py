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
    throttle=inngest.Throttle(
        limit=1,
        period=datetime.timedelta(seconds=5),
        key="event.data.pdf_path",
        burst=2,
    ),
    rate_limit=inngest.RateLimit(
        limit=1,
        period=datetime.timedelta(hours=4),
        key="event.data.pdf_path",
    ),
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


@inngest_client.create_function(
    fn_id="RAG: Query PDF",
    retries=0,
    throttle=inngest.Throttle(
        limit=1,
        period=datetime.timedelta(seconds=5),
        key="event.data.question",
        burst=2,
    ),
    rate_limit=inngest.RateLimit(
        limit=1,
        period=datetime.timedelta(hours=4),
        key="event.data.question",
    ),
    trigger=inngest.TriggerEvent(event="rag/query"),
)
async def rag_query(ctx: inngest.Context) -> RAGQueryResult:
    def _search(question: str, top_k: int = 5):
        query_embedding = embed_texts([question])[0]
        db = QdrantStorage()
        search_results = db.search(query_vector=query_embedding, top_k=top_k)
        return RAGSearchResult(
            contexts=search_results["contexts"], sources=search_results["sources"]
        )

    question = ctx.event.data.get("question")
    top_k = ctx.event.data.get("top_k", 5)

    if not question:
        raise ValueError("question is required in event data")

    search_result = await ctx.step.run(
        "Search Vector DB",
        lambda: _search(question, top_k),
        output_type=RAGSearchResult,
    )

    context_block = "\n\n".join(f"- {ctx}" for ctx in search_result.contexts)
    user_context = (
        "The following context was retrieved from the documents:\n\n"
        f"Context:\n{context_block}\n\n"
        f"Question: {question}\n"
        "Answer consisely based on the above context."
    )

    adapter = ai.openai.Adapter(
        auth_key=os.getenv("OPENAI_API_KEY"), model="gpt-4-turbo"
    )

    response = await ctx.step.ai.infer(
        step_id="Generate Answer",
        adapter=adapter,
        body={
            "max_tokens": 1024,
            "temperature": 0.2,
            "messages": [
                {
                    "role": "system",
                    "content": "you answer questions based on provided context.",
                },
                {"role": "user", "content": user_context},
            ],
        },
    )
    answer = response["choices"][0]["message"]["content"].strip()

    return RAGQueryResult(
        answer=answer,
        sources=search_result.sources,
        num_contexts=len(search_result.contexts),
    ).model_dump()


app = FastAPI()

inngest.fast_api.serve(app, inngest_client, functions=[rag_ingest_pdf, rag_query])
