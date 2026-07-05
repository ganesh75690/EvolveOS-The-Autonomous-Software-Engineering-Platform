from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "EvolveOS API"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str = Field(default="sqlite:///./evolveos.db", alias="DATABASE_URL")
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    secret_key: str = Field(default="change-me-in-production", alias="SECRET_KEY")
    access_token_expire_minutes: int = 60 * 8
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    max_repository_files: int = 500
    max_file_size_bytes: int = 200_000


@lru_cache
def get_settings() -> Settings:
    return Settings()
