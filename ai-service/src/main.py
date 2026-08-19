from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
import contextlib

from src.database.connection import engine, Base, get_db
from src.api.routes import rag_router

# ==========================================
# Lifecycle Events (Startup & Shutdown)
# ==========================================
@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # On Startup: Ensure pgvector extension and tables exist
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)
    yield
    # On Shutdown: Close database connections
    await engine.dispose()

# ==========================================
# Initialize FastAPI Application
# ==========================================
app = FastAPI(
    title="AI Microservice (RAG)",
    description="Python worker service for handling Gemini Embeddings and pgvector semantic search.",
    version="1.0.0",
    lifespan=lifespan
)

# Include the RAG routes from our modular router
app.include_router(rag_router.router)

# ==========================================
# Health Check Endpoint
# ==========================================
@app.get("/health", tags=["Health"])
async def health_check(db: AsyncSession = Depends(get_db)):
    """
    Checks the health status of the service and database connection.
    """
    try:
        await db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"disconnected: {str(e)}"

    return {
        "status": "healthy", 
        "database": db_status,
        "service": "ai-service"
    }