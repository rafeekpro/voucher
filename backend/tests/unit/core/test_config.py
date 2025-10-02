"""Tests for configuration management system.

Following TDD principles - tests are written BEFORE implementation.
"""

import os
import pytest
from unittest.mock import patch


class TestSettingsBasicConfiguration:
    """Test basic configuration loading and defaults."""

    def test_settings_loads_with_required_env_vars(self, monkeypatch):
        """Test that Settings loads successfully with all required variables."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key-12345")

        # Act
        from app.core.config import Settings

        settings = Settings()

        # Assert
        assert settings.DATABASE_URL == "postgresql://user:pass@localhost/db"
        assert settings.SECRET_KEY == "test-secret-key-12345"
        assert settings.APP_NAME == "Fitness Booking API"
        assert settings.ENVIRONMENT == "development"

    def test_settings_uses_default_values(self, monkeypatch):
        """Test that Settings uses sensible defaults."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")

        # Act
        from app.core.config import Settings

        settings = Settings()

        # Assert
        assert settings.HOST == "0.0.0.0"
        assert settings.PORT == 8000
        assert settings.RELOAD is False
        assert settings.DEBUG is False
        assert settings.DB_POOL_SIZE == 10
        assert settings.DB_MAX_OVERFLOW == 20
        assert settings.REDIS_HOST == "redis"
        assert settings.REDIS_PORT == 6379
        assert settings.JWT_ALGORITHM == "HS256"
        assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 15
        assert settings.REFRESH_TOKEN_EXPIRE_DAYS == 7

    def test_settings_validates_required_fields_on_validation(self):
        """Test that validation catches missing required fields."""
        # Arrange - no env vars set
        with patch.dict(os.environ, {}, clear=True):
            # Act & Assert
            from app.core.config import Settings

            settings = Settings()

            # Should fail validation since required fields are empty
            with pytest.raises(ValueError):
                settings.validate_required_for_env()

    def test_settings_allows_optional_fields_to_be_none(self, monkeypatch):
        """Test that optional configuration fields can be None."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")

        # Act
        from app.core.config import Settings

        settings = Settings()

        # Assert
        assert settings.GOOGLE_CLIENT_ID is None
        assert settings.GOOGLE_CLIENT_SECRET is None
        assert settings.STRIPE_SECRET_KEY is None
        assert settings.REDIS_PASSWORD is None


class TestSettingsEnvironmentSpecificValidation:
    """Test environment-specific validation rules."""

    def test_development_environment_allows_missing_external_services(
        self, monkeypatch
    ):
        """Test that development environment doesn't require external service keys."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")
        monkeypatch.setenv("ENVIRONMENT", "development")

        # Act
        from app.core.config import get_settings

        settings = get_settings.cache_clear() or get_settings()

        # Assert
        assert settings.ENVIRONMENT == "development"
        # Should not raise any validation errors

    def test_production_environment_requires_secret_key(self, monkeypatch):
        """Test that production environment requires SECRET_KEY."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("ENVIRONMENT", "production")
        # SECRET_KEY intentionally missing

        # Act & Assert
        from app.core.config import Settings, get_settings

        settings = Settings()
        get_settings.cache_clear()

        with pytest.raises(ValueError, match="SECRET_KEY is required"):
            settings.validate_required_for_env()

    def test_production_environment_requires_stripe_key(self, monkeypatch):
        """Test that production environment requires STRIPE_SECRET_KEY."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY", "production-secret-key")
        monkeypatch.setenv("ENVIRONMENT", "production")
        # STRIPE_SECRET_KEY intentionally missing

        # Act & Assert
        from app.core.config import Settings, get_settings

        settings = Settings()
        get_settings.cache_clear()

        with pytest.raises(ValueError, match="STRIPE_SECRET_KEY"):
            settings.validate_required_for_env()

    def test_production_environment_requires_sendgrid_key(self, monkeypatch):
        """Test that production environment requires SENDGRID_API_KEY."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY", "production-secret-key")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_live_test")
        monkeypatch.setenv("ENVIRONMENT", "production")
        # SENDGRID_API_KEY intentionally missing

        # Act & Assert
        from app.core.config import Settings, get_settings

        settings = Settings()
        get_settings.cache_clear()

        with pytest.raises(ValueError, match="SENDGRID_API_KEY"):
            settings.validate_required_for_env()

    def test_production_environment_passes_with_all_required_keys(self, monkeypatch):
        """Test that production environment validates successfully with all keys."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY", "production-secret-key-very-secure")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_live_test")
        monkeypatch.setenv("SENDGRID_API_KEY", "SG.test.key")
        monkeypatch.setenv("ENVIRONMENT", "production")

        # Act
        from app.core.config import get_settings

        get_settings.cache_clear()
        settings = get_settings()

        # Assert
        assert settings.ENVIRONMENT == "production"
        # Should not raise any validation errors


class TestSettingsSingletonBehavior:
    """Test that settings uses singleton pattern via lru_cache."""

    def test_get_settings_returns_same_instance(self, monkeypatch):
        """Test that get_settings() returns cached instance."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")

        # Act
        from app.core.config import get_settings

        get_settings.cache_clear()
        settings1 = get_settings()
        settings2 = get_settings()

        # Assert
        assert settings1 is settings2


class TestSettingsCORSConfiguration:
    """Test CORS configuration parsing."""

    def test_cors_origins_default_is_list(self, monkeypatch):
        """Test that CORS_ORIGINS defaults to list of localhost."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")

        # Act
        from app.core.config import Settings

        settings = Settings()

        # Assert
        assert isinstance(settings.CORS_ORIGINS, list)
        assert "http://localhost:3000" in settings.CORS_ORIGINS

    def test_cors_origins_parses_comma_separated_string(self, monkeypatch):
        """Test that CORS_ORIGINS can parse comma-separated values."""
        # Arrange
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")
        monkeypatch.setenv(
            "CORS_ORIGINS",
            "http://localhost:3000,https://example.com,https://app.example.com",
        )

        # Act
        from app.core.config import Settings

        settings = Settings()

        # Assert
        assert len(settings.CORS_ORIGINS) == 3
        assert "http://localhost:3000" in settings.CORS_ORIGINS
        assert "https://example.com" in settings.CORS_ORIGINS
        assert "https://app.example.com" in settings.CORS_ORIGINS


class TestSettingsDockerSecretsSupport:
    """Test support for Docker secrets via _FILE suffix."""

    def test_reads_secret_from_file_when_file_suffix_provided(
        self, monkeypatch, tmp_path
    ):
        """Test that settings can read secrets from files (Docker secrets pattern)."""
        # Arrange
        secret_file = tmp_path / "secret_key"
        secret_file.write_text("super-secret-password-from-file")

        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        monkeypatch.setenv("SECRET_KEY_FILE", str(secret_file))

        # Act
        from app.core.config import Settings

        settings = Settings()

        # Assert - Settings should read from file when _FILE suffix is present
        assert settings.SECRET_KEY == "super-secret-password-from-file"


class TestSettingsErrorMessages:
    """Test that configuration errors provide helpful messages."""

    def test_missing_database_url_has_helpful_error(self):
        """Test that missing DATABASE_URL shows helpful error message."""
        # Arrange
        with patch.dict(os.environ, {"SECRET_KEY": "test"}, clear=True):
            # Act & Assert
            from app.core.config import Settings

            settings = Settings()

            # Validation should fail with helpful message
            with pytest.raises(ValueError, match="DATABASE_URL"):
                settings.validate_required_for_env()

    def test_missing_secret_key_has_helpful_error(self):
        """Test that missing SECRET_KEY shows helpful error message."""
        # Arrange
        with patch.dict(
            os.environ,
            {"DATABASE_URL": "postgresql://user:pass@localhost/db"},
            clear=True,
        ):
            # Act & Assert
            from app.core.config import Settings

            settings = Settings()

            # Validation should fail with helpful message
            with pytest.raises(ValueError, match="SECRET_KEY"):
                settings.validate_required_for_env()
