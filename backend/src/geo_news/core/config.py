"""Application settings loaded from the environment."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed runtime configuration.

    Defaults allow the API to boot in development; production must supply real
    credentials through the environment or a secrets manager.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "HK 3D News Geo-Map"
    environment: str = "development"
    api_prefix: str = "/api/v1"

    database_url: str = "postgresql+asyncpg://geo:geo@localhost:5432/geo_news"
    redis_url: str = "redis://localhost:6379/0"
    auto_create_schema: bool = True

    admin_api_token: str = "dev-admin-token"
    google_maps_api_key: str | None = None
    llm_api_key: str | None = None
    nominatim_base_url: str = "https://nominatim.openstreetmap.org"
    nominatim_user_agent: str = "hk-3d-news/1.0 (ops@example.com)"
    map_style_url: str = "https://tiles.openfreemap.org/styles/bright"

    retention_days: int = 90
    google_cache_days: int = 30
    nominatim_min_interval_seconds: float = 1.1
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:8000"]
    rate_limit_reports_per_minute: int = 10
    rate_limit_admin_per_minute: int = 60
    raccoon_max_calls_per_run: int = 50

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings singleton."""

    return Settings()
