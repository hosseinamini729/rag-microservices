import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch
from src.main import app

# Create a hypothetical 3072-dimensional vector (matching output of gemini-embedding-001) for database testing
MOCK_VECTOR = [0.1] * 3072 

# ==========================================
# Test 1: Ingest Endpoint
# ==========================================
@pytest.mark.asyncio
@patch("src.api.routes.rag_router.generate_embedding")
async def test_ingest_document_chunk(mock_generate_embedding):
    """
    Test the ingest endpoint: checks whether the received text,
    after vector simulation, is successfully stored in the database or not.
    """
    # Instead of requesting Google, return our hypothetical vector
    mock_generate_embedding.return_value = MOCK_VECTOR
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        payload = {
            "document_id": 999,  # a test ID
            "content": "This is a dummy text chunk for testing the ingestion pipeline."
        }
        response = await client.post("/rag/ingest", json=payload)
        
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "chunk_id" in data
    assert data["message"] == "Text chunk successfully vectorized and stored."


# ==========================================
# Test 2: Search Endpoint
# ==========================================
@pytest.mark.asyncio
@patch("src.api.routes.rag_router.generate_query_embedding")
async def test_search_similar_chunks(mock_query_embedding):
    """
    Test the search endpoint: checks whether the system can use a hypothetical
    vector to find the nearest texts from the pgvector database.
    """
    mock_query_embedding.return_value = MOCK_VECTOR
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        payload = {
            "query": "dummy search query",
            "limit": 2
        }
        response = await client.post("/rag/search", json=payload)
        
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert isinstance(data["results"], list)
    # Since we stored data in the previous step, at least one result should be returned
    assert data["total_results"] > 0 
    assert "similarity_score" in data["results"][0]


# ==========================================
# Test 3: Ask Endpoint (Full RAG Pipeline)
# ==========================================
@pytest.mark.asyncio
@patch("src.api.routes.rag_router.generate_query_embedding")
@patch("src.api.routes.rag_router.generate_rag_response")
async def test_ask_rag_system(mock_rag_response, mock_query_embedding):
    """
    Test the final endpoint: retrieval from the real database + simulation of text generation by Gemini.
    """
    mock_query_embedding.return_value = MOCK_VECTOR
    mock_rag_response.return_value = "This is a mocked answer generated strictly from the retrieved context."
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        payload = {
            "query": "What is the meaning of this test?",
            "limit": 3
        }
        response = await client.post("/rag/ask", json=payload)
        
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["answer"] == "This is a mocked answer generated strictly from the retrieved context."
    assert type(data["sources_used"]) is int