"""Application configuration using pydantic-settings.

Centralizes environment-driven settings and exposes a cached getter.
"""

from __future__ import annotations

from functools import lru_cache
from typing import List, Optional

from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    """Typed configuration for the application."""

    model_config = ConfigDict(env_file=".env", case_sensitive=False)

    app_name: str = "fastapi-template"
    debug: bool = False
    database_url: Optional[str] = None
    redis_url: Optional[str] = None
    cors_origins: List[str] = []
    # Internal service-to-service authentication (disabled when empty)
    internal_api_key: Optional[str] = None
    # Rate limiting
    rate_limit_enabled: bool = False
    rate_limit_default: str = "60/minute"


@lru_cache()
def get_settings() -> Settings:
    """Return a cached Settings instance loaded from environment/.env."""

    return Settings()
