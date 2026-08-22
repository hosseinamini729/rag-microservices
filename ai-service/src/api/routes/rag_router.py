from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.database.connection import get_db
from src.database.models import DocumentChunk
from src.services.chunking_service import chunk_text
from src.schemas.rag_schemas import (
    DocumentIngestRequest, 
    VectorSearchRequest, 
    VectorSearchResponse,
    RagResponse
)
from src.services.gemini_service import (
    generate_embedding, 
    generate_query_embedding, 
    generate_rag_response
)

# Initialize the router for RAG-related endpoints
router = APIRouter(prefix="/rag", tags=["RAG API"])

@router.post("/ingest", response_model=dict)
async def ingest_document_chunk(request: DocumentIngestRequest, db: AsyncSession = Depends(get_db)):
    """
    Splits a document into chunks, generates vector embeddings, and stores them in the database.
    """
    text_chunks = chunk_text(request.content)
    if not text_chunks:
        raise HTTPException(status_code=400, detail="Empty content, nothing to ingest.")

    created_chunks = []
    try:
        for piece in text_chunks:
            vector_embedding = await generate_embedding(piece)
            new_chunk = DocumentChunk(
                document_id=request.document_id,
                content=piece,
                embedding=vector_embedding,
            )
            db.add(new_chunk)
            created_chunks.append(new_chunk)
        await db.commit()
        return {
            "status": "success",
            "chunks_created": len(created_chunks),
            "message": f"{len(created_chunks)} chunk(s) vectorized and stored.",
        }
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=502, detail=f"Embedding/storage failed: {e}")

@router.post("/search", response_model=VectorSearchResponse)
async def search_similar_chunks(request: VectorSearchRequest, db: AsyncSession = Depends(get_db)):
    """
    Converts a search query into a vector embedding and retrieves the most 
    semantically similar text chunks from PostgreSQL using cosine distance.
    """
    try:
        query_vector = await generate_query_embedding(request.query)
        
        distance_col = DocumentChunk.embedding.cosine_distance(query_vector).label("distance")
        statement = (
            select(DocumentChunk, distance_col)
            .order_by(distance_col)
            .limit(request.limit)
        )
        
        result = await db.execute(statement)
        rows = result.all()
        
        results = [
            {
                "id": chunk.id,
                "document_id": chunk.document_id,
                "content": chunk.content,
                "similarity_score": round(1.0 - float(distance), 4)
            }
            for chunk, distance in rows
        ]
        
        return VectorSearchResponse(
            status="success",
            query=request.query,
            total_results=len(results),
            results=results
        )
    except Exception as e:
        return VectorSearchResponse(status="error", query=request.query, total_results=0, results=[], message=str(e))

@router.post("/ask", response_model=RagResponse)
async def ask_rag_system(request: VectorSearchRequest, db: AsyncSession = Depends(get_db)):
    """
    The complete RAG pipeline: vectorizes query, retrieves context, 
    and generates an answer using the Gemini LLM.
    """
    try:
        query_vector = await generate_query_embedding(request.query)
        
        distance_col = DocumentChunk.embedding.cosine_distance(query_vector).label("distance")
        statement = (
            select(DocumentChunk.content, distance_col)
            .order_by(distance_col)
            .limit(request.limit)
        )
        
        result = await db.execute(statement)
        rows = result.all()
        
        if not rows:
            return RagResponse(
                status="success", 
                query=request.query, 
                answer="I do not have enough information in my database to answer this question.", 
                sources_used=0
            )
            
        context_chunks = [chunk_content for chunk_content, distance in rows]
        final_answer = await generate_rag_response(request.query, context_chunks)
        
        return RagResponse(
            status="success",
            query=request.query,
            answer=final_answer,
            sources_used=len(context_chunks)
        )
    except Exception as e:
        return RagResponse(status="error", query=request.query, answer="", sources_used=0, message=str(e))