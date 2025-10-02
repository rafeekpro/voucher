# Configuration Guide

This document describes the configuration system for the Fitness Booking Application.

## Table of Contents

- [Overview](#overview)
- [Backend Configuration](#backend-configuration)
- [Frontend Configuration](#frontend-configuration)
- [Environment-Specific Configuration](#environment-specific-configuration)
- [Docker Secrets](#docker-secrets)
- [Security Best Practices](#security-best-practices)
- [Troubleshooting](#troubleshooting)

## Overview

The application uses environment variables for configuration, supporting multiple environments (development, staging, production) with proper validation and type safety.

**Key Features:**

- Type-safe configuration using Pydantic (backend) and TypeScript (frontend)
- Environment variable validation at startup
- Docker secrets support for production
- Environment-specific requirements
- Helpful error messages for missing/invalid configuration

## Backend Configuration

### File Location

- `backend/app/core/config.py` - Configuration module
- `backend/.env` - Environment variables (DO NOT COMMIT)
- `backend/.env.example` - Template with all variables

### Quick Start

1. Copy the example file:
   ```bash
   cd backend
   cp .env.example .env
   ```

2. Edit `.env` with your values:
   ```bash
   # Required fields
   DATABASE_URL=postgresql://user:password@localhost:5432/dbname
   SECRET_KEY=your-very-secure-secret-key-here

   # Optional for development
   STRIPE_SECRET_KEY=sk_test_...
   SENDGRID_API_KEY=SG...
   ```

3. Configuration is automatically loaded on application startup.

### Configuration Fields

#### Required Fields (All Environments)

- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - Secret key for JWT signing (32+ random bytes recommended)

#### Required Fields (Production Only)

- `STRIPE_SECRET_KEY` - Stripe API key for payments
- `SENDGRID_API_KEY` - SendGrid API key for emails

#### Optional Fields

See `backend/.env.example` for complete list with descriptions.

### Validation

Configuration is validated at startup via `validate_required_for_env()`:

```python
from app.core.config import settings

# Settings are automatically validated when imported
# If validation fails, application won't start

# Access configuration
database_url = settings.DATABASE_URL
jwt_algorithm = settings.JWT_ALGORITHM
```

### Custom Validators

#### CORS Origins

CORS_ORIGINS accepts comma-separated list of allowed origins:

```bash
# Single origin
CORS_ORIGINS=http://localhost:3000

# Multiple origins
CORS_ORIGINS=http://localhost:3000,https://example.com,https://app.example.com
```

Parsed into Python list automatically.

#### Docker Secrets

Use `_FILE` suffix to read secrets from files (Docker secrets pattern):

```bash
# Instead of:
SECRET_KEY=my-secret

# Use:
SECRET_KEY_FILE=/run/secrets/secret_key
```

The validator will read the file content automatically.

### Usage in Code

```python
from app.core.config import settings

# Access any setting
print(settings.APP_NAME)
print(settings.DATABASE_URL)
print(settings.DEBUG)

# Settings is a singleton (cached)
# Multiple imports return same instance
```

## Frontend Configuration

### File Location

- `frontend/src/config.ts` - Configuration module
- `frontend/.env.local` - Development environment (DO NOT COMMIT)
- `frontend/.env.production` - Production environment (DO NOT COMMIT)
- `frontend/.env.example` - Template with all variables

### Quick Start

1. Copy the example file:
   ```bash
   cd frontend
   cp .env.example .env.local
   ```

2. Edit `.env.local` with your values:
   ```bash
   VITE_API_URL=http://localhost:8000
   VITE_ENVIRONMENT=development
   VITE_GOOGLE_CLIENT_ID=your-client-id
   VITE_STRIPE_PUBLIC_KEY=pk_test_...
   ```

3. Configuration is loaded at build time.

### Configuration Fields

#### Required Fields

- `VITE_API_URL` - Backend API URL

#### Required Fields (Production Only)

- `VITE_GOOGLE_CLIENT_ID` - Google OAuth Client ID
- `VITE_STRIPE_PUBLIC_KEY` - Stripe publishable key

#### Optional Fields

- `VITE_ENVIRONMENT` - Environment name (development/staging/production)
- `VITE_DEBUG` - Enable debug logging
- `VITE_APP_VERSION` - Application version

### Validation

Configuration is validated when the module is imported:

```typescript
import config from './config';

// If validation fails, application won't load
// Error message shows which variables are missing

console.log(config.apiUrl); // string
console.log(config.environment); // 'development' | 'staging' | 'production'
console.log(config.debug); // boolean
```

### Security Note

**IMPORTANT:** Frontend configuration is **PUBLIC**. Only use public/publishable keys:

- ✅ Stripe **publishable** key (`pk_test_...` or `pk_live_...`)
- ✅ Google OAuth **Client ID** (not the secret!)
- ❌ **NEVER** expose API secrets or private keys

## Environment-Specific Configuration

### Development

**Purpose:** Local development with hot reload and debugging.

**Backend (`backend/.env`):**
```bash
ENVIRONMENT=development
DEBUG=true
RELOAD=true
DATABASE_URL=postgresql://app_user:changeme@localhost:5432/fitness_dev
SECRET_KEY=dev-secret-key-not-for-production
# External services can be empty (use mocks)
```

**Frontend (`frontend/.env.local`):**
```bash
VITE_API_URL=http://localhost:8000
VITE_ENVIRONMENT=development
VITE_DEBUG=true
# Public keys can be test/sandbox versions
```

### Staging

**Purpose:** Pre-production testing with production-like environment.

**Backend (`backend/.env.staging`):**
```bash
ENVIRONMENT=staging
DEBUG=false
RELOAD=false
DATABASE_URL=postgresql://app_user:secure_pass@staging-db:5432/fitness_staging
SECRET_KEY=strong-random-secret-for-staging
STRIPE_SECRET_KEY=sk_test_... # Use test mode
SENDGRID_API_KEY=SG.staging...
```

**Frontend (`frontend/.env.staging`):**
```bash
VITE_API_URL=https://api-staging.example.com
VITE_ENVIRONMENT=staging
VITE_DEBUG=false
VITE_STRIPE_PUBLIC_KEY=pk_test_...
```

### Production

**Purpose:** Live production environment.

**Backend (`backend/.env.production`):**
```bash
ENVIRONMENT=production
DEBUG=false
RELOAD=false
DATABASE_URL=postgresql://app_user:very_secure_pass@prod-db:5432/fitness_prod
SECRET_KEY=very-strong-random-secret-32plus-chars
STRIPE_SECRET_KEY=sk_live_...
SENDGRID_API_KEY=SG.production...

# Use Docker secrets in production:
# SECRET_KEY_FILE=/run/secrets/secret_key
# STRIPE_SECRET_KEY_FILE=/run/secrets/stripe_key
```

**Frontend (`frontend/.env.production`):**
```bash
VITE_API_URL=https://api.example.com
VITE_ENVIRONMENT=production
VITE_DEBUG=false
VITE_GOOGLE_CLIENT_ID=prod-client-id.apps.googleusercontent.com
VITE_STRIPE_PUBLIC_KEY=pk_live_...
```

## Docker Secrets

### Why Docker Secrets?

Docker secrets provide secure secret management in production:

- Secrets stored encrypted in Docker Swarm
- Mounted as files in `/run/secrets/`
- Never exposed as environment variables
- Proper access control and auditing

### Setup

1. Create secrets in Docker Swarm:
   ```bash
   echo "my-secret-key" | docker secret create secret_key -
   echo "sk_live_..." | docker secret create stripe_key -
   ```

2. Configure docker-compose for production:
   ```yaml
   # docker-compose.prod.yml
   version: '3.8'

   services:
     api:
       image: fitness-booking-api:latest
       secrets:
         - secret_key
         - stripe_key
       environment:
         SECRET_KEY_FILE: /run/secrets/secret_key
         STRIPE_SECRET_KEY_FILE: /run/secrets/stripe_key

   secrets:
     secret_key:
       external: true
     stripe_key:
       external: true
   ```

3. Application automatically reads from files when `_FILE` suffix is used.

### Supported Secrets

Currently, the `_FILE` suffix is supported for:

- `SECRET_KEY_FILE`

To add more, extend the validator in `backend/app/core/config.py`:

```python
@field_validator("STRIPE_SECRET_KEY", mode="before")
@classmethod
def load_stripe_from_file(cls, v):
    if not v or v == "":
        secret_file = os.getenv("STRIPE_SECRET_KEY_FILE")
        if secret_file and os.path.exists(secret_file):
            with open(secret_file, "r") as f:
                return f.read().strip()
    return v or ""
```

## Security Best Practices

### Backend Secrets

1. **Never commit `.env` files**
   - Always use `.env.example` as template
   - Add `.env*` to `.gitignore` (except `.env.example`)

2. **Generate strong SECRET_KEY**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

3. **Use different keys per environment**
   - Development: Can be simple for convenience
   - Staging: Strong, but separate from production
   - Production: Maximum security, rotate regularly

4. **Protect production secrets**
   - Use Docker secrets or KMS/Vault in production
   - Never expose in logs or error messages
   - Limit access to production `.env` files

### Frontend Configuration

1. **Only PUBLIC keys on frontend**
   - Stripe: Use publishable key (`pk_*`)
   - Google OAuth: Use Client ID (not secret)

2. **Different keys per environment**
   - Development: Test/sandbox keys
   - Production: Live keys with proper domain restrictions

3. **Domain restrictions**
   - Configure OAuth authorized origins
   - Configure Stripe authorized domains
   - Prevents unauthorized use of keys

## Troubleshooting

### Backend: "ValidationError: DATABASE_URL Field required"

**Problem:** Missing required environment variable.

**Solution:**
```bash
# Check .env file exists
ls -la backend/.env

# Copy from example if missing
cp backend/.env.example backend/.env

# Edit and add DATABASE_URL
vi backend/.env
```

### Backend: "Missing required config for production"

**Problem:** Production environment requires additional secrets.

**Solution:**
```bash
# Ensure all production secrets are set
cat backend/.env

# Must have:
# - SECRET_KEY (non-empty)
# - STRIPE_SECRET_KEY
# - SENDGRID_API_KEY
```

### Frontend: "Configuration validation failed: VITE_API_URL is required"

**Problem:** Missing required frontend configuration.

**Solution:**
```bash
# Check .env.local exists
ls -la frontend/.env.local

# Copy from example if missing
cp frontend/.env.example frontend/.env.local

# Edit and add VITE_API_URL
vi frontend/.env.local

# Restart Vite dev server
npm run dev
```

### Docker Secrets Not Working

**Problem:** Secret file exists but value is empty.

**Debug:**
```bash
# Check if secret file exists in container
docker exec <container> ls -la /run/secrets/

# Check file content
docker exec <container> cat /run/secrets/secret_key

# Verify environment variable points to file
docker exec <container> env | grep SECRET_KEY_FILE
```

**Common issues:**
- Secret not created in Docker Swarm
- Wrong file path in environment variable
- File permissions issue in container

### CORS Errors in Browser

**Problem:** API rejecting requests due to CORS.

**Solution:**
```bash
# Backend: Check CORS_ORIGINS includes frontend URL
# In backend/.env:
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Frontend: Check VITE_API_URL matches backend URL
# In frontend/.env.local:
VITE_API_URL=http://localhost:8000
```

## Testing Configuration

### Backend Tests

```bash
cd backend
source .venv/bin/activate
pytest tests/unit/core/test_config.py -v
```

Tests validate:
- Loading from environment variables
- Default values
- Required field validation
- Environment-specific requirements
- Docker secrets support
- CORS parsing
- Error messages

### Frontend Tests

Configuration is validated at module load time. If config loads successfully, validation passed.

```bash
cd frontend
npm run dev
# Check console for "Configuration loaded" message
```

## Adding New Configuration

### Backend

1. Add field to `Settings` class:
   ```python
   class Settings(BaseSettings):
       # ...existing fields...

       NEW_SETTING: str = Field(default="default_value")
   ```

2. Add to `.env.example`:
   ```bash
   # New Setting Description
   NEW_SETTING=default_value
   ```

3. Add test in `test_config.py`:
   ```python
   def test_new_setting_has_default(self, monkeypatch):
       monkeypatch.setenv("DATABASE_URL", "postgresql://...")
       monkeypatch.setenv("SECRET_KEY", "test")
       settings = Settings()
       assert settings.NEW_SETTING == "default_value"
   ```

4. Update documentation in this file.

### Frontend

1. Add field to `Config` interface:
   ```typescript
   export interface Config {
       // ...existing fields...

       newSetting: string;
   }
   ```

2. Load in `loadConfig()`:
   ```typescript
   const config: Config = {
       // ...existing fields...

       newSetting: import.meta.env.VITE_NEW_SETTING || 'default',
   };
   ```

3. Add to `.env.example`:
   ```bash
   # New Setting Description
   VITE_NEW_SETTING=default_value
   ```

4. Add to `ImportMetaEnv` interface:
   ```typescript
   interface ImportMetaEnv {
       // ...existing fields...

       readonly VITE_NEW_SETTING: string;
   }
   ```

5. Update documentation in this file.

## Reference

### Backend Environment Variables

See `backend/.env.example` for complete reference with descriptions.

### Frontend Environment Variables

See `frontend/.env.example` for complete reference with descriptions.

### Configuration Files

- Backend:
  - `backend/app/core/config.py` - Configuration module
  - `backend/tests/unit/core/test_config.py` - Configuration tests
  - `backend/.env.example` - Environment template

- Frontend:
  - `frontend/src/config.ts` - Configuration module
  - `frontend/.env.example` - Environment template

### External Resources

- [Pydantic Settings Documentation](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [Vite Environment Variables](https://vitejs.dev/guide/env-and-mode.html)
- [Docker Secrets](https://docs.docker.com/engine/swarm/secrets/)
- [Twelve-Factor App: Config](https://12factor.net/config)
