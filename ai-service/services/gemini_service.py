import os
import google.generativeai as genai

# Fetch the API key from environment variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("CRITICAL: GEMINI_API_KEY environment variable is missing.")

# Configure the Gemini SDK
genai.configure(api_key=GEMINI_API_KEY)

async def generate_embedding(text: str) -> list[float]:
    """
    Generates a vector embedding for a given text using Google's embedding model.
    
    Args:
        text (str): The text chunk to be vectorized.
        
    Returns:
        list[float]: A list of floating-point numbers representing the vector.
    """
    # 'text-embedding-004' is the recommended model for general text embeddings
    model_name = 'models/text-embedding-004'
    
    # Generate the embedding with task type optimized for document retrieval
    response = genai.embed_content(
        model=model_name,
        content=text,
        task_type="retrieval_document"
    )
    
    return response['embedding']

async def generate_query_embedding(text: str) -> list[float]:
    """
    Generates a vector embedding for a user search query using Google's embedding model.
    Task type is set to 'retrieval_query' for optimal semantic matching against stored documents.
    
    Args:
        text (str): The search query text.
        
    Returns:
        list[float]: A list of floating-point numbers representing the query vector.
    """
    model_name = 'models/text-embedding-004'
    
    response = genai.embed_content(
        model=model_name,
        content=text,
        task_type="retrieval_query"
    )
    
    return response['embedding']