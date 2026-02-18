from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')

    OLLAMA_BASE_URL: str = Field(..., description="Base URL for the Ollama API")
    OLLAMA_MODEL: str = Field(default="gemma3", description="Name of the Ollama model to use")
    OLLAMA_TIMEOUT: int = Field(default=30, description="Timeout for Ollama requests in seconds")

settings = Settings()
