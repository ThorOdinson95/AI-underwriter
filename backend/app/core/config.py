from __future__ import annotations

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI Dynamic Underwriting"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = True
    api_prefix: str = "/api"

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_db: str = "underwriting"

    # The LLM writes a customer-facing explanation only. It is never used to
    # calculate risk, detect fraud, or make an approval decision.
    ollama_enabled: bool = False
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "qwen3:8b"
    ollama_timeout_seconds: float = 60.0
    # Supply a unique Fernet key through DATA_ENCRYPTION_KEY outside development.
    data_encryption_key: str = "ZGV2ZWxvcG1lbnQta2V5LTMyeW1hdGVyaWFsISE="

    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000", "http://localhost:5173"])

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, value: object) -> object:
        """Tolerate hosting providers that set DEBUG to a deployment label."""
        if isinstance(value, str) and value.lower() in {"release", "production", "staging"}:
            return False
        return value


settings = Settings()
