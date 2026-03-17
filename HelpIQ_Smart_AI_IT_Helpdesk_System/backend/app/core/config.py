
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "HelpIQ – Smart AI IT Helpdesk System"
    debug: bool = True

    mongo_url: str = "mongodb://localhost:27017"
    mongo_db_name: str = "helpiq"

    openai_api_key: str | None = None
    openai_model: str = "gpt-5-mini"
    openai_timeout_seconds: float = 30.0

    seed_on_startup: bool = True
    data_dir: str = str(Path(__file__).resolve().parents[2] / "data")

    backend_cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.backend_cors_origins.split(",") if origin.strip()]


settings = Settings()
