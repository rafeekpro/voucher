#!/usr/bin/env python3
"""Configuration verification script.

Demonstrates the configuration system and validates it works correctly.
"""

import os
import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))


def main():
    """Verify configuration system."""
    print("=" * 70)
    print("CONFIGURATION VERIFICATION")
    print("=" * 70)

    # Set test environment variables
    os.environ["DATABASE_URL"] = "postgresql://test:test@localhost:5432/test"
    os.environ["SECRET_KEY"] = "test-secret-key-for-demo"
    os.environ["ENVIRONMENT"] = "development"
    os.environ["CORS_ORIGINS"] = "http://localhost:3000,https://example.com"

    print("\n1. Loading configuration...")
    try:
        from app.core.config import settings, get_settings

        print("   ✓ Configuration module imported successfully")
    except Exception as e:
        print(f"   ✗ Failed to import configuration: {e}")
        return 1

    print("\n2. Verifying required fields...")
    try:
        assert settings.DATABASE_URL == "postgresql://test:test@localhost:5432/test"
        assert settings.SECRET_KEY == "test-secret-key-for-demo"
        print("   ✓ Required fields loaded correctly")
    except AssertionError as e:
        print(f"   ✗ Required field validation failed: {e}")
        return 1

    print("\n3. Verifying default values...")
    try:
        assert settings.HOST == "0.0.0.0"
        assert settings.PORT == 8000
        assert settings.DB_POOL_SIZE == 10
        assert settings.JWT_ALGORITHM == "HS256"
        print("   ✓ Default values are correct")
    except AssertionError as e:
        print(f"   ✗ Default value validation failed: {e}")
        return 1

    print("\n4. Verifying CORS parsing...")
    try:
        assert isinstance(settings.CORS_ORIGINS, list)
        assert len(settings.CORS_ORIGINS) == 2
        assert "http://localhost:3000" in settings.CORS_ORIGINS
        assert "https://example.com" in settings.CORS_ORIGINS
        print("   ✓ CORS origins parsed correctly")
    except AssertionError as e:
        print(f"   ✗ CORS parsing failed: {e}")
        return 1

    print("\n5. Verifying singleton pattern...")
    try:
        get_settings.cache_clear()
        settings1 = get_settings()
        settings2 = get_settings()
        assert settings1 is settings2
        print("   ✓ Singleton pattern working (same instance)")
    except AssertionError:
        print("   ✗ Singleton pattern failed (different instances)")
        return 1

    print("\n6. Verifying environment-specific validation...")
    try:
        # Development should pass without external services
        settings.validate_required_for_env()
        print("   ✓ Development validation passed")
    except ValueError as e:
        print(f"   ✗ Validation failed: {e}")
        return 1

    print("\n7. Testing production validation...")
    try:
        os.environ["ENVIRONMENT"] = "production"
        from app.core.config import Settings

        prod_settings = Settings()
        try:
            prod_settings.validate_required_for_env()
            print("   ✗ Should have failed without production secrets")
            return 1
        except ValueError as e:
            if "STRIPE_SECRET_KEY" in str(e) or "SENDGRID_API_KEY" in str(e):
                print("   ✓ Production validation correctly requires secrets")
            else:
                print(f"   ✗ Wrong error message: {e}")
                return 1
    except Exception as e:
        print(f"   ✗ Unexpected error: {e}")
        return 1

    print("\n8. Configuration summary...")
    print(f"   - APP_NAME: {settings.APP_NAME}")
    print(f"   - ENVIRONMENT: {settings.ENVIRONMENT}")
    print(f"   - DATABASE_URL: {settings.DATABASE_URL[:30]}...")
    print(f"   - HOST:PORT: {settings.HOST}:{settings.PORT}")
    print(f"   - CORS_ORIGINS: {settings.CORS_ORIGINS}")
    print(f"   - JWT_ALGORITHM: {settings.JWT_ALGORITHM}")
    print(f"   - DEBUG: {settings.DEBUG}")

    print("\n" + "=" * 70)
    print("✓ ALL CONFIGURATION CHECKS PASSED")
    print("=" * 70)
    print("\nConfiguration system is working correctly!")
    print("\nNext steps:")
    print("  1. Copy backend/.env.example to backend/.env")
    print("  2. Fill in your actual configuration values")
    print("  3. Run the application: uvicorn app.main:app --reload")
    print("\nSee docs/CONFIGURATION.md for detailed documentation.")
    print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
