"""Configuration management for TestDataFactory."""

import os
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    # Application
    app_name: str = Field(default="testdata-factory", description="Application name")
    app_version: str = Field(default="0.1.0", description="Application version")
    log_level: str = Field(default="INFO", description="Logging level")

    # Metadata database
    metadata_database: str = Field(
        default="duckdb", description="Metadata database type (duckdb or postgresql)"
    )
    metadata_connection_string: str = Field(
        default="testdata.duckdb", description="Metadata database connection string"
    )

    # LLM configuration
    llm_provider: str = Field(default="anthropic", description="LLM provider")
    anthropic_api_key: Optional[str] = Field(
        default=None, description="Anthropic API key"
    )
    llm_model: str = Field(
        default="claude-sonnet-4-20250514", description="LLM model to use"
    )
    llm_max_tokens: int = Field(default=4096, description="Maximum tokens for LLM")

    # Generation settings
    default_batch_size: int = Field(
        default=1000, description="Default batch size for insertions"
    )
    max_parallel_tables: int = Field(
        default=5, description="Maximum parallel table generation"
    )
    transaction_timeout: int = Field(
        default=300, description="Transaction timeout in seconds"
    )

    # Security
    encrypt_connections: bool = Field(
        default=True, description="Encrypt database credentials at rest"
    )
    secret_key: Optional[str] = Field(
        default=None, description="Secret key for encryption"
    )

    # API settings
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=8000, description="API port")
    api_workers: int = Field(default=4, description="API workers")
    api_cors_origins: list[str] = Field(
        default=["*"], description="CORS allowed origins"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


def get_settings() -> Settings:
    """Get application settings."""
    return Settings()


# Global settings instance
settings = get_settings()
