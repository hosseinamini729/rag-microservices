import google.generativeai as genai

# Import the centralized settings
from src.core.config import settings

# Fetch the API key from Pydantic settings
GEMINI_API_KEY = settings.gemini_api_key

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

async def generate_rag_response(query: str, context: list[str]) -> str:
    """
    Generates an answer to the user's query strictly based on the provided context
    using the Gemini 3.1 Flash-Lite text generation model.
    
    Args:
        query (str): The user's original question.
        context (list[str]): A list of relevant text chunks retrieved from the database.
        
    Returns:
        str: The generated response.
    """
    # 1. Select the updated text generation model
    # 'gemini-3.1-flash-lite' is highly optimized for fast, cost-effective RAG workflows
    model = genai.GenerativeModel('gemini-3.1-flash-lite')
    
    # 2. Combine all context chunks into a single string
    formatted_context = "\n\n--- DOCUMENT FRAGMENT ---\n\n".join(context)
    
    # 3. Construct the RAG prompt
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
    
    # 4. Generate the response
    response = model.generate_content(prompt)
    return response.text