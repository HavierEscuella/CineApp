"""Application settings read from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

ONE_DAY_MINUTES = 24 * 60


class Settings(BaseSettings):
    """All runtime configuration; every field can be overridden by an env variable."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./cineapp.db"
    jwt_secret: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = ONE_DAY_MINUTES
    notifications_dry_run: bool = True
    smtp_host: str = "localhost"
    smtp_port: int = 25
    smtp_sender: str = "noreply@cineapp.dev"
    scheduler_enabled: bool = False
    expiry_warning_days: int = 3
    scheduler_timezone: str = "Europe/Kyiv"
    admin_email: str = "admin@cineapp.dev"
    admin_password: str = "admin12345"
    cors_origins: str = "http://localhost:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
