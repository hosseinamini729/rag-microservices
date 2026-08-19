from fastapi import FastAPI
from pydantic import BaseModel

# Initialize the FastAPI application
app = FastAPI(
    title="AI Microservice (RAG)",
    description="Python worker service for handling Gemini Embeddings and pgvector semantic search.",
    version="1.0.0"
)

# ==========================================
# Health Check Endpoint
# ==========================================
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Returns the health status of the AI microservice.
    Useful for Docker and API Gateway to check if this service is alive.
    """
    return {
        "status": "healthy", 
        "service": "ai-service"
    }

# ==========================================
# Pydantic Models for Data Validation
# ==========================================
class QueryRequest(BaseModel):
    query: str

# ==========================================
# RAG Endpoints (Placeholders)
# ==========================================
@app.post("/rag/query", tags=["RAG"])
async def process_query(request: QueryRequest):
    """
    Placeholder endpoint for querying the RAG system.
    Later, this will vectorize the user's query and search in PostgreSQL.
    """
    return {
        "message": "Endpoint under construction", 
        "query_received": request.query
    }