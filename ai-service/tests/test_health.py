import pytest
from httpx import AsyncClient, ASGITransport
from src.main import app

# Mark this test to run asynchronously using pytest-asyncio
@pytest.mark.asyncio
async def test_health_check():
    """
    Test the /health endpoint to ensure the FastAPI service is running
    and the database connection is successfully established.
    """
    # Create an ASGI transport to bypass the network and directly interact with the FastAPI app
    transport = ASGITransport(app=app)
    
    # Initialize the async test client
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/health")
        
    # 1. Check if the HTTP status code is 200 OK
    assert response.status_code == 200
    
    # 2. Parse the JSON response
    data = response.json()
    
    # 3. Assert the expected response values
    assert data["status"] == "healthy"
    assert data["service"] == "ai-service"
    
    # Since the test runs with the real database attached via Docker, 
    # the status should be "connected" rather than "disconnected"
    assert data["database"] == "connected"