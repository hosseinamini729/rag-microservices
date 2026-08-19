from google import genai
from google.genai import types
from src.core.config import settings

# Initialize the official Google GenAI Client
client = genai.Client(api_key=settings.gemini_api_key)

async def generate_embedding(text: str) -> list[float]:
    """
    Generates a vector embedding for a given text using Google's official genai SDK.
    
    Args:
        text (str): The text chunk to be vectorized.
        
    Returns:
        list[float]: A list of floating-point numbers representing the vector.
    """
    response = client.models.embed_content(
        model='gemini-embedding-001',
        contents=text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT"
        )
    )
    
    # Extract floating-point vector values from response
    return response.embeddings[0].values


async def generate_query_embedding(text: str) -> list[float]:
    """
    Generates a vector embedding for a user search query using Google's official genai SDK.
    Task type is set to 'RETRIEVAL_QUERY' for optimal semantic matching.
    
    Args:
        text (str): The search query text.
        
    Returns:
        list[float]: A list of floating-point numbers representing the query vector.
    """
    response = client.models.embed_content(
        model='gemini-embedding-001',
        contents=text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY"
        )
    )
    
    return response.embeddings[0].values


async def generate_rag_response(query: str, context: list[str]) -> str:
    """
    Generates an answer to the user's query strictly based on the provided context
    using the Gemini 3.1 Flash-Lite model via the official genai SDK.
    
    Args:
        query (str): The user's original question.
        context (list[str]): A list of relevant text chunks retrieved from the database.
        
    Returns:
        str: The generated response.
    """
    formatted_context = "\n\n--- DOCUMENT FRAGMENT ---\n\n".join(context)
    
    prompt = f"""
    You are a helpful and precise document assistant. 
    Your task is to answer the user's question based strictly on the provided context documents.
    
    Instructions:
    - If the context does not contain the answer, politely state that you do not know based on the provided documents.
    - Do not use outside knowledge or hallucinate information.
    - Be concise and clear in your explanation.
    
    CONTEXT DOCUMENTS:
    {formatted_context}
    
    USER QUESTION: 
    {query}
    
    YOUR ANSWER:
    """
    
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite',
        contents=prompt,
    )
    
    return response.text