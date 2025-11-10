import os
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator
import uuid
from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession
from dataclasses import dataclass, field
from vector_db import QdrantStorage
from models import RAGChunkAndSrc, RAGUpsertResult, RAGSearchResult, RAGQueryResult
from data_loader import embed_texts, load_and_split_pdf

# Configure logging for debugging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class AppContext:
    """
    Context for the application.
    """
    isPDFIngested: bool = False
    pdf_chunks: RAGChunkAndSrc = None
    rag_upsert_result: RAGUpsertResult = None
    rag_search_result: RAGSearchResult = None
    rag_query_result: RAGQueryResult = None

@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncGenerator[AppContext, None]:
    """
    Lifespan manager for the application.
    Handles startup and shutdown lifecycle of the MCP server.
    """
    logger.info("🚀 Starting MCP server lifespan - startup phase")
    app_context = AppContext(isPDFIngested=False, pdf_chunks=None)
    
    try:
        # Startup: Load and process PDF
        
        try:
            logger.info("📄 Loading PDF from PDF/Graph.pdf")
            chunks = load_and_split_pdf("/Users/home/Library/Mobile Documents/com~apple~CloudDocs/Data/AI Python/Python-WS/MCP/LlamaIndex_Qdrant_RAG_Docker_LangChain/MCPServer/PDF/Graph.pdf")
            app_context.pdf_chunks = RAGChunkAndSrc(chunk=chunks, source_id="Graph.pdf")
            app_context.isPDFIngested = True
            logger.info(f"✅ PDF loaded successfully. Found {len(chunks)} chunks.")

            vecs = embed_texts(chunks)
            logger.info(f"Generated {len(vecs)} embeddings")

            ids = [
                str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{app_context.pdf_chunks.source_id}:{i}"))
                for i in range(len(chunks))
            ]
            payload = [{"text": chunks[i], "source": app_context.pdf_chunks.source_id} for i in range(len(chunks))]

            logger.info(f"Upserting {len(ids)} vectors to database")
            db = QdrantStorage()
            db.upsert(ids=ids, vector=vecs, payload=payload)
            logger.info("Successfully upserted vectors to database")
            app_context.rag_upsert_result = RAGUpsertResult(ingested=len(ids))
        except Exception as e:
            logger.error(f"❌ Failed to load PDF: {e}", exc_info=True)
            app_context.isPDFIngested = False

        # Yield the context - server is now running
        logger.info("✅ MCP server startup complete. Server is ready.")
        yield app_context
        
    except Exception as e:
        logger.error(f"❌ Error during server lifespan: {e}", exc_info=True)
        raise
    finally:
        # Cleanup: Shutdown phase
        logger.info("🛑 Starting MCP server lifespan - shutdown phase")
        logger.info("🧹 Cleaning up resources...")
        # Perform any necessary cleanup here
        # Note: Do NOT yield here - that was the bug!
        logger.info("✅ MCP server shutdown complete.")


mcp = FastMCP(
    name="RAGMCPServer",
    host="0.0.0.0",
    port=8098,
    stateless_http=True,
    lifespan=app_lifespan,
)

@mcp.tool(name="query_result", description="get the results from Graph vector db")
async def query(ctx: Context[ServerSession, AppContext], question: str) -> str:
    query_embedding = embed_texts(question)[0]
    db = QdrantStorage()
    search_results = db.search(query_vector=query_embedding, top_k=4)
    context_block = "\n\n".join(f"- {ctx}" for ctx in search_results["contexts"])

    return context_block

# @mcp.tool(name="add", description="Add two numbers together.")
# async def add(ctx: Context[ServerSession, AppContext], a: int, b: int) -> str: 
#     """
#     A simple tool that adds two numbers.
    
#     Args:
#         a: The first number to add
#         b: The second number to add
    
#     Returns:
#         The sum of a and b as a string
#     """
#     result = a + b
#     return str(result)


if __name__ == "__main__":
    import sys
    
    # Enable debug logging if DEBUG environment variable is set
    if os.getenv("DEBUG", "false").lower() == "true":
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("🐛 Debug mode enabled")
    
    transport = os.getenv("TRANSPORT", "streamable-http").lower()
    logger.info(f"🚀 Starting RAGMCPServer with {transport} transport")
    
    try:
        if transport == "stdio":
            logger.info("📡 Using stdio transport")
            mcp.run(transport=transport)
        elif transport == "sse":
            logger.info(f"📡 Using SSE transport on {mcp.host}:{mcp.port}")
            mcp.run(transport=transport)
        elif transport == "streamable-http":
            mcp.run(transport="streamable-http")
        else:
            raise ValueError(f"Unsupported transport: {transport}")
    except KeyboardInterrupt:
        logger.info("⏹️  Server stopped by user (KeyboardInterrupt)")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Fatal error starting server: {e}", exc_info=True)
        sys.exit(1)
