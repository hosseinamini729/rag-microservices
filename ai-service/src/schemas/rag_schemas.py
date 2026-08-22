from pydantic import BaseModel, Field
from typing import List, Optional

class DocumentIngestRequest(BaseModel):
    """
    Schema for validating incoming text chunks before vectorization and ingestion.
    """
    document_id: int
    content: str

class VectorSearchRequest(BaseModel):
    """
    Schema for validating user search queries for semantic retrieval.
    """
    query: str = Field(..., min_length=1)
    limit: int = Field(default=4, ge=1, le=50)

class SearchResultItem(BaseModel):
    """
    Schema representing a single retrieved text chunk from the database.
    """
    id: int
    document_id: int
    content: str
    similarity_score: float

class VectorSearchResponse(BaseModel):
    """
    Schema for the response of the semantic search endpoint.
    """
    status: str
    query: str
    total_results: int
    results: List[SearchResultItem]
    message: Optional[str] = None

class RagResponse(BaseModel):
    """
    Schema for the final generated answer from the Gemini LLM.
    """
    status: str
    query: str
    answer: str
    sources_used: int
    message: Optional[str] = None