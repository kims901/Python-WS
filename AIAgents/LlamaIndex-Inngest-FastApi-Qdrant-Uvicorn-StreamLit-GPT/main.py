import logging
from fastapi import FastAPI
import inngest
import inngest.fast_api
from inngest.experimental import ai
from dotenv import load_dotenv
import uuid
import os
import datetime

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
async def ingest_pdf(event: inngest.Event):
    return {"status": "completed"}


app = FastAPI()

inngest.fast_api.serve(app, inngest_client, functions=[ingest_pdf])
