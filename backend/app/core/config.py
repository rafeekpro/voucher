"""Application configuration management using Pydantic Settings.

This module provides type-safe configuration with environment variable support,
validation, and Docker secrets integration.
"""

import os
from functools import lru_cache
from typing import Optional, Union

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support.

    All settings can be overridden via environment variables.
    Required fields must be set or validation will fail.
    """

    # Application
    APP_NAME: str = "Fitness Booking API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = False

    # Database
    DATABASE_URL: str = Field(default="", description="Database connection URL")
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_ECHO: bool = False

    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0

    # Security
    SECRET_KEY: str = Field(
        default=""
    )  # Required, but allow empty for validation later
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # OAuth
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None

    # External Services
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None
    SENDGRID_API_KEY: Optional[str] = None
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None

    # CORS (stored as string, parsed to list by validator)
    CORS_ORIGINS: Union[str, list[str]] = Field(default="http://localhost:3000")

    # Logging
    LOG_LEVEL: str = "INFO"

    # Monitoring
    ENABLE_METRICS: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
        # Disable JSON parsing for fields that might contain commas
        env_parse_none_str="None",
    )

    @field_validator("CORS_ORIGINS", mode="after")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS_ORIGINS from comma-separated string to list."""
        if isinstance(v, str):
            # Handle comma-separated string
            if "," in v:
                return [origin.strip() for origin in v.split(",")]
            # Single origin string
            return [v.strip()] if v.strip() else []
        return v if isinstance(v, list) else [v]

    @field_validator("SECRET_KEY", mode="before")
    @classmethod
    def load_secret_from_file(cls, v):
        """Load secret from file if SECRET_KEY_FILE is set (Docker secrets pattern)."""
        if not v or v == "":
            # Check if there's a _FILE variant
            secret_file = os.getenv("SECRET_KEY_FILE")
            if secret_file and os.path.exists(secret_file):
                with open(secret_file, "r") as f:
                    return f.read().strip()
        return v or ""

    def validate_required_for_env(self):
        """Validate environment-specific required fields.

        Production requires additional secrets that are optional in development.
        Also validates that core required fields are present.

        Raises:
            ValueError: If required fields are missing for the current environment.
        """
        # Always require these fields
        if not self.DATABASE_URL:
            raise ValueError("DATABASE_URL is required")
        if not self.SECRET_KEY:
            raise ValueError("SECRET_KEY is required")

        # Production-specific requirements
        if self.ENVIRONMENT == "production":
            required = [
                ("STRIPE_SECRET_KEY", self.STRIPE_SECRET_KEY),
                ("SENDGRID_API_KEY", self.SENDGRID_API_KEY),
            ]
            missing = [name for name, value in required if not value]
            if missing:
                raise ValueError(f"Missing required config for production: {missing}")


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance (singleton pattern).

    Returns:
        Settings: Validated application settings.

    Raises:
        ValueError: If environment-specific validation fails.
    """
    settings = Settings()
    settings.validate_required_for_env()
    return settings


# Global settings instance for convenience
settings = get_settings()
