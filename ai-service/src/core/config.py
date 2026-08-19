from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    Application settings and environment variables management.
    Pydantic will automatically validate and load these from the environment.
    """
    gemini_api_key: str
    database_url: str

    class Config:
        # Instructs Pydantic to read from a .env file if variables are not in the OS environment
        env_file = ".env"
        env_file_encoding = "utf-8"
        # Allows for case-insensitive matching (e.g., GEMINI_API_KEY matches gemini_api_key)
        case_sensitive = False

# Instantiate the settings object to be imported across the application
settings = Settings()