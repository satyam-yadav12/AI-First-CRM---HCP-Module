from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    groq_api_key: str = ""
    database_url: str = "sqlite:///./hcp_crm.db"
    groq_model: str = "llama-3.3-70b-versatile"
    groq_context_model: str = "llama-3.3-70b-versatile"


settings = Settings()
