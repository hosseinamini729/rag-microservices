import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

# Read the database URL from environment variables set in docker-compose
DATABASE_URL = os.getenv("DATABASE_URL")

# Create the database engine asynchronously
engine = create_async_engine(
    DATABASE_URL, 
    echo=True, # This option prints SQL logs in the terminal (useful for debugging)
    future=True
)

# Create a factory for generating database sessions
async_session_maker = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# Base class for our database models
Base = declarative_base()

# A generator for Dependency Injection in FastAPI routes
async def get_db():
    """
    Inject the database session into endpoints.
    After the request ends, the session is closed automatically.
    """
    async with async_session_maker() as session:
        yield session