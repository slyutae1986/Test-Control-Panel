from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Platform settings loaded from environment variables."""
    model_config = SettingsConfigDict(env_prefix="PLATFORM_", case_sensitive=False, extra="ignore")

    database_url: str
    redis_url: str

    # Where executor writes artifacts (shared volume path)
    artifact_root: str = "/data/artifacts"

    allow_cors: bool = True

    # Security: executor callback signing (HMAC) - optional for now
    executor_callback_secret: str | None = None
    executor_callback_clock_skew_seconds: int = 300
