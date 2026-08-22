from sqlalchemy import Column, Integer, ForeignKey, Text
from pgvector.sqlalchemy import Vector
from src.database.connection import Base

class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    
    # The ID of the document this text chunk belongs to (will be linked to the documents table in NestJS later)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    
    # The chunked text content
    content = Column(Text, nullable=False)
    
    # The numerical vector of the text. Gemini models usually have a vector length of 768.
    embedding = Column(Vector(3072), nullable=False)