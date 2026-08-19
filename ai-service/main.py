from fastapi import FastAPI, Depends
from sqlalchemy import text, select
from database.connection import engine, Base, get_db
from database.models import DocumentChunk
from sqlalchemy.ext.asyncio import AsyncSession
import contextlib
from pydantic import BaseModel
from services.gemini_service import generate_embedding, generate_query_embedding, generate_rag_response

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

# ==========================================
# Pydantic Schemas for Request Validation
# ==========================================
class DocumentIngestRequest(BaseModel):
    """
    Schema for validating incoming chunks of text before ingestion.
    """
    document_id: int
    content: str

# ==========================================
# RAG Endpoints
# ==========================================
@app.post("/rag/ingest", tags=["RAG"])
async def ingest_document_chunk(request: DocumentIngestRequest, db: AsyncSession = Depends(get_db)):
    """
    Receives a chunk of text, generates its vector embedding using Gemini API,
    and stores both the raw text and the vector in the PostgreSQL database.
    """
    try:
        # 1. Generate the embedding vector for the text content
        vector_embedding = await generate_embedding(request.content)
        
        # 2. Create a new database record
        new_chunk = DocumentChunk(
            document_id=request.document_id,
            content=request.content,
            embedding=vector_embedding
        )
        
        # 3. Add to session and commit to the database
        db.add(new_chunk)
        await db.commit()
        await db.refresh(new_chunk)
        
        return {
            "status": "success",
            "chunk_id": new_chunk.id,
            "message": "Text chunk successfully vectorized and stored."
        }
        
    except Exception as e:
        # Rollback the transaction in case of any failure
        await db.rollback()
        return {
            "status": "error", 
            "message": str(e)
        }

# ==========================================
# Pydantic Schemas for Request Validation
# ==========================================
class VectorSearchRequest(BaseModel):
    """
    Schema for validating search query requests.
    """
    query: str
    limit: int = 4

# ==========================================
# RAG Endpoints
# ==========================================
@app.post("/rag/search", tags=["RAG"])
async def search_similar_chunks(request: VectorSearchRequest, db: AsyncSession = Depends(get_db)):
    """
    Converts a search query into a vector embedding and retrieves the most 
    semantically similar text chunks from PostgreSQL using cosine distance.
    """
    try:
        # 1. Generate the query embedding using the retrieval_query task type
        query_vector = await generate_query_embedding(request.query)
        
        # 2. Query PostgreSQL using pgvector cosine_distance
        distance_col = DocumentChunk.embedding.cosine_distance(query_vector).label("distance")
        statement = (
            select(DocumentChunk, distance_col)
            .order_by(distance_col)
            .limit(request.limit)
        )
        
        result = await db.execute(statement)
        rows = result.all()
        
        # 3. Format retrieved results and calculate similarity score (1 - distance)
        results = [
            {
                "id": chunk.id,
                "document_id": chunk.document_id,
                "content": chunk.content,
                "similarity_score": round(1.0 - float(distance), 4)
            }
            for chunk, distance in rows
        ]
        
        return {
            "status": "success",
            "query": request.query,
            "total_results": len(results),
            "results": results
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

# ==========================================
# RAG Endpoints (Add to the end of main.py)
# ==========================================
@app.post("/rag/ask", tags=["RAG"])
async def ask_rag_system(request: VectorSearchRequest, db: AsyncSession = Depends(get_db)):
    """
    The complete RAG pipeline:
    1. Vectorizes the user's query.
    2. Retrieves relevant context from the database.
    3. Generates a natural language answer using the Gemini LLM.
    """
    try:
        # Step 1: Generate the query embedding
        query_vector = await generate_query_embedding(request.query)
        
        # Step 2: Retrieve relevant context chunks (Top 3 most relevant)
        distance_col = DocumentChunk.embedding.cosine_distance(query_vector).label("distance")
        statement = (
            select(DocumentChunk.content, distance_col)
            .order_by(distance_col)
            .limit(3)
        )
        
        result = await db.execute(statement)
        rows = result.all()
        
        # Check if any relevant documents were found
        if not rows:
            return {
                "status": "success",
                "query": request.query,
                "answer": "I do not have enough information in my database to answer this question.",
                "sources_used": 0
            }
        
        # Extract just the text content for the LLM
        context_chunks = [chunk_content for chunk_content, distance in rows]
        
        # Step 3: Generate the final answer using Gemini LLM
        final_answer = await generate_rag_response(request.query, context_chunks)
        
        return {
            "status": "success",
            "query": request.query,
            "answer": final_answer,
            "sources_used": len(context_chunks)
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }