from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Application settings and environment variables management.
    """
    gemini_api_key: str
    database_url: str

    # Updated to use SettingsConfigDict for Pydantic V2 compatibility
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

# Instantiate the settings object to be imported across the application
settings = Settings()