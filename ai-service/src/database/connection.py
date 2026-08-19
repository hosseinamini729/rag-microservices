from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

# Import the centralized settings
from src.core.config import settings

# Read the database URL from Pydantic settings instead of os.getenv
DATABASE_URL = settings.database_url

# Create the async database engine
engine = create_async_engine(
    DATABASE_URL, 
    echo=True, 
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