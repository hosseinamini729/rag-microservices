from fastapi import FastAPI, Depends
from sqlalchemy import text
from database.connection import engine, Base, get_db
from database.models import DocumentChunk
from sqlalchemy.ext.asyncio import AsyncSession
import contextlib

# ==========================================
# Lifecycle Events (Startup & Shutdown)
# ==========================================
@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # When the server starts:
    async with engine.begin() as conn:
        # 1. First, the vector extension must be installed in the database (if it doesn't exist)
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        
        # 2. Then, we create the tables defined in the models.py file
        await conn.run_sync(Base.metadata.create_all)
    
    yield # The application is running here
    
    # When the server shuts down:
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

# ==========================================
# Health Check Endpoint
# ==========================================
@app.get("/health", tags=["Health"])
async def health_check(db: AsyncSession = Depends(get_db)):
    """
    Check the health of the service and database connection.
    """
    try:
        # A simple query to test the connection
        await db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"disconnected: {str(e)}"

    return {
        "status": "healthy", 
        "database": db_status,
        "service": "ai-service"
    }