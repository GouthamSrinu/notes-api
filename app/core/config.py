from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application config, populated from environment variables / .env."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "notes-api"
    environment: str = "dev"
    database_url: str

    secret_key: str
    access_token_expire_minutes: int = 60*24 # 1 day

    # Comma-separated list of origins the React app will be served from.
    cors_origins: str = "http://localhost:5173"

    # Personal AI server (Ollama + LiteLLM, exposed via ngrok) -- see
    # project_personal_ai_server memory for the full stack.
    ai_server_base_url: str = "https://stroller-librarian-hazing.ngrok-free.dev/v1"
    ai_server_api_key: str

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]


@lru_cache
def get_settings() -> Settings:
    """Cached so Settings() is only constructed once per process."""
    return Settings()
