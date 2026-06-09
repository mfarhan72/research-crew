from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    openai_api_key: str
    tavily_api_key: str
    anthropic_api_key: str = ""
    cors_origins: List[str] = ["http://localhost:3000"]
    openai_model: str = "gpt-4o"
    max_research_history: int = 10

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
