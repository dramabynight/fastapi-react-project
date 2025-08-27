# FastAPI Template Principles (Provider‑Agnostic, Docker‑Ready)

> [!WARNING]
> **Action Required: Project TODOs**
>
> - **TODO: Align with Frontend i18n Strategy.** The new frontend guide (`frontend/docs/REACT_FRONTEND_PRINCIPLES_UPDATED.md`) outlines an internationalization strategy using `react-i18next`. The backend must be updated to support this. Key considerations include:
>   1.  Handling the `Accept-Language` header for returning localized error messages.
>   2.  Supporting a `?lang=` query parameter on relevant endpoints to serve localized content from the database.
>   3.  Defining a database schema (e.g., using JSONB) for storing translatable text.
>
> - **TODO: Implement Custom Observability Endpoint.** The frontend guide specifies a custom logging utility that sends structured logs and errors to a `/api/v1/log` endpoint. This endpoint needs to be implemented. Key tasks include:
>   1.  Creating the `/api/v1/log` endpoint in FastAPI.
>   2.  Defining a robust PostgreSQL schema for storing structured logs, taking inspiration from Sentry's data model (e.g., capturing level, context, stack traces, tags). The goal is to create a Sentry-like experience for internal review.
>   3.  Integrating this data with an admin panel (e.g., Starlette-Admin) for viewing and filtering logs.
>   4.  Ensuring the endpoint can handle payloads in the format defined in `frontend/docs/REACT_FRONTEND_PRINCIPLES_UPDATED.md`.

## Table of Contents
- [Overview](#overview)
- [Project Architecture](#project-architecture)
  - [Core Concept](#core-concept)
  - [Technology Stack](#technology-stack)
- [Critical Principle: API Schema Separation](#critical-principle-api-schema-separation)
- [File Structure Standards](#file-structure-standards)
  - [Domain-Driven Design (DDD)](#domain-driven-design-ddd)
- [Dependency Injection](#dependency-injection)
- [Error Handling and Validation](#error-handling-and-validation)
- [Development Workflow](#development-workflow)
- [Testing & CI/CD](#testing--cicd)
- [Best Practices](#best-practices)
- [Authentication & Security](#authentication--security)
- [REST API Core Principles](#rest-api-core-principles)
- [Public Endpoint Security (Summary)](#public-endpoint-security-summary)
- [Health Endpoints](#health-endpoints)
- [Docker: Containerization (Provider‑Agnostic)](#docker-containerization-provideragnostic)
  - [Orchestrating Local Services (Docker Compose)](#orchestrating-local-services-docker-compose)
- [Environment Configuration](#environment-configuration)
- [References & Inspiration](#references--inspiration)

## Overview

This document defines a generic, reusable FastAPI template that is independent of any cloud or vendor. It is optimized for local development, containerization with Docker, and clean project structure. Use it as a starting point for any new FastAPI service and deploy the resulting container to your platform of choice.

## Project Architecture

### Core Concept
The template follows a clean REST API architecture with:
1. HTTP endpoints organized by API version and feature domain
2. Clear separation of API schemas, services, repositories, and infrastructure
3. Strong typing and validation with Pydantic v2
4. Provider‑agnostic containerization via Docker

### Technology Stack
- Backend: FastAPI (>= 0.116.1) — Modern, high‑performance web framework with type hints and OpenAPI docs
- ASGI Server: Uvicorn (>= 0.30.0) — Production‑grade ASGI server with excellent performance
- Validation: Pydantic (>= 2.11.7) — Fast validation and serialization with clean V2 APIs
- Settings: pydantic‑settings (>= 2.3.0) — Typed environment configuration
- ORM: SQLAlchemy (>= 2.0.42) — 2.x style ORM/Core with robust ecosystem and 2.0 unified API
- Migrations: Alembic (>= 1.12.0) — Versioned, revertible database migrations
- Database: PostgreSQL (>= 14) — Reliable, feature‑rich relational database
- Queues: arq (>= 0.25.0) — AsyncIO job queues and simple RPC on Redis
- Broker/Cache: Redis (>= 6) — Backing store for arq and general caching
- Testing: pytest (>= 7.4) + httpx (>= 0.24) — Async test client and concise test syntax
- Lint/Format: ruff (>= 0.4) — Blazingly fast linting and formatting
- Python: (>= 3.12) — Modern typing features and performance
- Containers: Docker (>= 24) + Docker Compose v2 — Provider‑agnostic containerization and local orchestration
- Dependency Management: uv (>= 0.2) + pyproject.toml (PEP 621)
  — Fast installs, reproducible environments, modern packaging metadata
- Task Runner: just (>= 1.0) + Justfile
  — Simple, reproducible command automation for common workflows
- Environment Files: .env (default) and optional .envrc (direnv) for dev convenience
  — Portable defaults with opt‑in shell automation
- Password Hashing: argon2-cffi (>= 23.1) or passlib[bcrypt] (>= 1.7)
  — Secure password storage with modern hashing algorithms
- Auth Tokens: PyJWT (>= 2.8) or python-jose (>= 3.3)
  — Provider‑agnostic JWT generation/verification

  Frontend:
- Frontend Tooling (note): Bun — modern JavaScript runtime and package manager for frontend; no pip/requirements used on the frontend

Automation & Dependency Updates:
- Dependabot — automatically keeps Python deps and GitHub Actions up to date (see `.github/dependabot.yml`)



## 🔒 Critical Principle: API Schema Separation

### Core Design Principle
Design API schemas for external consumption, not internal persistence. Do not expose database models from endpoints.

### Why This Matters
1. Security: sensitive/internal fields never leak
2. Flexibility: DB and API can evolve independently
3. UX: responses optimized for clients, not storage
4. Versioning: stable external contracts over time

### Implementation Strategy

#### Request/Response Models (Pydantic v2)
```python
# app/schemas/user_schemas.py
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional

class UserCreateRequest(BaseModel):
    display_name: str = Field(min_length=3, max_length=50)
    email_address: EmailStr
    password: str = Field(min_length=8)

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: str
    display_name: str
    email_address: str
    account_status: str
    member_since: str
    last_active: Optional[str] = None
```

#### API Endpoints with Clear Contracts
```python
# app/api/v1/users.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.user_schemas import UserCreateRequest, UserResponse
from app.core.deps import get_db_session
from app.models.user import User  # SQLModel/SQLAlchemy model (internal)

router = APIRouter(prefix='/users', tags=['users'])

@router.post('/', response_model=UserResponse, status_code=201)
async def create_user(payload: UserCreateRequest, db: Session = Depends(get_db_session)) -> UserResponse:
    try:
        db_user = User(
            username=payload.display_name,
            email=payload.email_address,
            password_hash=hash_password(payload.password),
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return UserResponse(
            user_id=str(db_user.id),
            display_name=db_user.username,
            email_address=db_user.email,
            account_status='active',
            member_since=db_user.created_at.strftime('%Y-%m-%d'),
        )
    except Exception as exc:  # Prefer domain-specific exceptions in real code
        raise HTTPException(status_code=500, detail=f'Failed to create user: {exc}')
```

## File Structure Standards

### Recommended Organization (Layered + DDD by Domain)
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── core/                   # Core application components
│   │   ├── __init__.py
│   │   ├── config.py              # Pydantic Settings
│   │   ├── deps.py                # Dependency providers (DB, services)
│   │   ├── exceptions.py          # Exception types + handlers
│   │   ├── logging.py             # Logging configuration
│   │   └── security.py            # Auth, CORS, rate limiting hooks
│   ├── auth/                   # Authentication module (provider-agnostic)
│   │   ├── __init__.py
│   │   ├── router.py           # Login/refresh/logout, token endpoints
│   │   ├── schemas.py          # LoginRequest, TokenResponse, etc.
│   │   ├── models.py           # UserCredentials / Keys (optional)
│   │   ├── deps.py     # current_user, require_scopes, etc.
│   │   ├── config.py           # JWT settings (issuer, audience, ttl)
│   │   ├── constants.py        # Claims, scopes
│   │   ├── exceptions.py       # Auth errors
│   │   ├── service.py          # Token issue/verify, password hashing
│   │   └── utils.py            # Helpers (e.g., token decoding)
│   ├── domains/                # Domain-first structure (DDD)
│   │   ├── module_a/
│   │   │   ├── models.py       # Domain models
│   │   │   ├── routes.py       # Domain endpoints
│   │   │   └── schemas.py      # Domain API schemas
│   │   └── module_b/
│   │       ├── models.py
│   │       ├── routes.py
│   │       └── schemas.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── health.py
│   │   │   └── routes.py          # Aggregates domain routers (e.g., domains.module_a.routes)
│   ├── schemas/                   # Pydantic API schemas
│   │   ├── __init__.py
│   │   └── user_schemas.py
│   ├── models/                    # SQLAlchemy models (internal)
│   │   ├── __init__.py
│   │   ├── base.py
│   │   └── user.py
│   ├── services/                  # Generic service clients & shared services
│   │   ├── __init__.py
│   │   ├── worker.py              # ARQ worker settings / enqueue helpers
│   │   ├── cache.py               # Redis cache utilities (optional)
│   │   ├── email_service.py       # Provider-agnostic email (SMTP/SES/SendGrid)
│   │   ├── storage_service.py     # Object storage abstraction (S3/GCS/Azure)
│   │   ├── payment_service.py     # Payment abstraction (e.g., Stripe)
│   │   ├── notification_service.py# Push/SMS/notifications orchestrator
│   │   ├── http_client.py         # Shared HTTP client (retry, timeouts, tracing)
│   │   ├── feature_flags.py       # Feature flag provider interface
│   │   └── audit_log_service.py   # Append-only audit/event logging
│   └── utils/
│       └── __init__.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── core/
│   │   ├── __init__.py
│   │   └── test_health.py
│   ├── auth/
│   │   ├── __init__.py
│   │   └── test_auth_routes.py
│   ├── domains/
│   │   ├── module_a/
│   │   │   ├── __init__.py
│   │   │   ├── test_routes.py
│   │   │   ├── test_models.py
│   │   │   └── test_schemas.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── test_worker.py
│   └── integration/
│       ├── __init__.py
│       └── test_api.py
├── alembic/                       # Optional migrations (with Alembic)
├── Dockerfile
├── alembic.ini                    # Alembic configuration (backend)
├── pyproject.toml                 # Primary backend package metadata and deps (uv)
├── uv.lock                        # Backend lockfile for reproducible installs with uv
├── .env.example
├── .gitignore
├── Justfile                       # Backend tasks (run, format, lint, test)
└── README.md
frontend/
└── (reserved for React app)
```

### What goes where?

- **`app/core/config.py` (settings)**: Typed configuration via `pydantic-settings`. Put only configuration definition and simple factories here: service URLs, feature toggles, DB/Redis URLs, security parameters (CORS origins, JWT issuer/audience/exp), timeouts, etc. Expose a cached `get_settings()`.
- **`app/api/v1/routes.py` (router aggregation)**: Aggregate versioned routers. Do not put business logic, DB calls, or settings here. It should only include routers and apply shared prefixes/tags/dependencies.
- **`app/domains/*/routes.py` (domain endpoints)**: Define domain-specific endpoints. Keep these thin; delegate to services. Accept/return Pydantic schemas.
- **`app/services/*` (business/integration layer)**: Implement the actual logic and external integrations (DB, cache, HTTP calls, queues). Services return domain objects or DTOs used by schemas.
- **`app/utils/*` (stateless helpers)**: Small, generic utilities that are not domain-specific (e.g., datetime helpers, slug/ID generators, hashing wrappers that aren’t auth-specific). If a helper is domain-specific, place it next to that domain or service.

Example aggregator (`app/api/v1/routes.py`):

```python
from fastapi import APIRouter
from app.api.v1.health import router as health_router
from app.domains.module_a.routes import router as module_a_router
from app.domains.module_b.routes import router as module_b_router

api_router = APIRouter(prefix='/api/v1')
api_router.include_router(health_router)
api_router.include_router(module_a_router, prefix='/module-a', tags=['module-a'])
api_router.include_router(module_b_router, prefix='/module-b', tags=['module-b'])
```

Example settings (`app/core/config.py`):

```python
from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = 'dienstplan'
    debug: bool = False
    database_url: str | None = None
    redis_url: str | None = None
    cors_origins: list[str] = []
    jwt_issuer: str | None = None
    jwt_audience: str | None = None
    jwt_access_ttl_seconds: int = 3600

    class Config:
        env_file = '.env'
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

Example utils (`app/utils/datetime.py`):

```python
from datetime import datetime, timezone

def utc_now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()
```

Notes
- Prefer domain routers under `app/api/v1/` and domain schemas under `app/schemas/`.
- Keep DB models internal under `app/models/`; never return them directly from endpoints.
- For larger apps, prefer `app/domains/` (DDD) with per‑domain `models.py`, `routes.py`, `schemas.py`; aggregate routers in `app/api/v1/routes.py`.
- Optional repository layer: introduce only if you need a dedicated abstraction for complex queries or transaction boundaries. Otherwise, keep DB access within domain services.

#### Domain-Driven Design (DDD)
- Organize business logic by domain in `app/domains/`
- Domain packages encapsulate their own models, schemas, and routes
- Shared or cross‑cutting models live in `app/models/` (e.g., base mappings, common users/roles)
- API remains decoupled via explicit request/response schemas; do not return ORM models directly

## Dependency Injection

Use FastAPI `Depends` for request‑scoped resources (DB session, authenticated user) and for injecting service instances. Avoid over‑engineering; prefer simple function‑level dependencies. For long‑lived singletons (settings, clients), use module‑level factories with caching.

```python
# app/core/deps.py
from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = 'fastapi-template'
    debug: bool = False
    database_url: str | None = None

    class Config:
        env_file = '.env'   # Prefer .env; support .envrc via direnv for local shells
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

### Async dependency example (DB session)

Prefer an async SQLAlchemy 2.x engine and async session dependency to avoid blocking the event loop and thread‑pool overhead.

```python
# app/core/deps.py (DB)
from collections.abc import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.core.config import get_settings

settings = get_settings()
engine = create_async_engine(settings.database_url, pool_pre_ping=True)
async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

async def get_db_session() -> AsyncIterator[AsyncSession]:
    async with async_session() as session:
        yield session
```

```python
# app/api/v1/users.py (usage)
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.deps import get_db_session
from app.models.user import User

router = APIRouter(prefix='/users', tags=['users'])

@router.get('/')
async def list_users(db: AsyncSession = Depends(get_db_session)):
    result = await db.execute(select(User))
    return [
        {
            'user_id': str(row.User.id),
            'display_name': row.User.username,
        }
        for row in result
    ]
```

Note: If a sync‑only library is unavoidable, isolate it using a thread pool (e.g., `anyio.to_thread.run_sync`) instead of blocking the event loop. Prefer async‑first libraries whenever possible.

## Error Handling and Validation

Define domain‑specific exceptions and register handlers to return consistent JSON responses. Validate all inputs with Pydantic v2 models and field validators.

```python
# app/core/exceptions.py
from fastapi import Request
from fastapi.responses import JSONResponse

class ResourceNotFound(Exception):
    def __init__(self, resource: str, resource_id: str):
        super().__init__(f'{resource} {resource_id} not found')
        self.resource = resource
        self.resource_id = resource_id

async def resource_not_found_handler(_: Request, exc: ResourceNotFound):
    return JSONResponse(status_code=404, content={'error': 'Not Found', 'detail': str(exc)})
```

## Development Workflow

### API-First Development
1. **Schema Design**: Define Pydantic models for all API inputs/outputs
2. **Service Implementation**: Implement business logic in service layer
3. **API Implementation**: Create FastAPI endpoints with proper validation
4. **Testing**: Comprehensive testing of all layers

### Key Principles
1. **Type Safety**: Leverage Python type hints throughout
2. **Async First**: Define endpoints and dependencies as async; use async/await for all I/O. Prefer async database sessions (SQLAlchemy 2.x async engine) and async authentication dependencies to avoid thread‑pool overhead.
3. **Clear Separation**: API, service, and business logic layers
4. **Configuration**: Environment-based configuration with Pydantic Settings
5. **Testing**: Unit and integration tests for all components

@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(app=app, base_url='http://test') as client:
        resp = await client.get('/api/v1/health')
        assert resp.status_code == 200
```

## Best Practices

- API design: descriptive routes, proper status codes, examples in docs
- Security: validate inputs, set CORS intentionally, never log secrets
- Performance: async/await for I/O, reuse connections, cache when appropriate
- Type safety: rely on type hints throughout
- Versioning: prefix routes with `/api/v1` and plan for `/api/v2`
- Lint/format: use ruff to keep code clean

## Authentication & Security

- Secure password hashing by default: recommend `argon2-cffi` or `passlib[bcrypt]` with appropriate parameters and peppering where applicable.
- JWT authentication: optional section with FastAPI dependency hooks (access/refresh tokens). Keep provider‑agnostic; wire to your IdP of choice later.
- CORS: configure intentionally per environment; default to least privilege.
- Secrets: use environment variables and avoid logging sensitive data.

Note: If your deployment provides auth (e.g., gateway/OIDC proxy), this template defers to that and scopes JWT to service‑internal needs only.

Recommended auth endpoints and dependencies
- `POST /api/v1/auth/login` → issues access/refresh tokens
- `POST /api/v1/auth/refresh` → rotates access tokens
- `POST /api/v1/auth/logout` → optional server-side invalidation/blacklist
- Dependency examples: `current_user`, `require_scopes(['admin'])`

## REST API Core Principles

- Resource‑based URLs with nouns; proper HTTP verbs (GET, POST, PUT, PATCH, DELETE)
- Stateless requests, clear content types, and versioning via `/api/v1`
- Consistent status codes: 200, 201, 204, 400, 401, 403, 404, 409, 422, 429, 500
- Consistent error shape (JSON) with code/title/detail and optional source pointer
- Pagination (offset or cursor), filtering, sorting, and field selection as query params

See extended guidance in `REST_API_PRINCIPLES.md` for detailed patterns and examples.

## Testing & CI/CD

Testing stack (backend)
- pytest, pytest-asyncio, httpx
- pytest-cov (coverage), pytest-mock
- ruff (lint + format)

Recommended tests
- API endpoint tests (e.g., `tests/test_api.py`)
- Health checks (e.g., `tests/test_health.py`)
- Model tests (e.g., `tests/test_models.py`)
- Service/business logic tests (e.g., `tests/test_services.py`)

Continuous Integration
- GitHub Actions: run linting, unit/integration tests, and coverage on pushes and PRs
- pre-commit: ruff check/format, quick tests; optional comprehensive test script

Coverage
- Enable coverage reports via `pytest-cov` and upload in CI (e.g., Codecov)

## Health Endpoints

```python
# app/api/v1/health.py
from fastapi import APIRouter
from datetime import datetime

router = APIRouter(prefix='/health', tags=['health'])

@router.get('')
async def health_check():
    return {
        'status': 'healthy',
        'service': 'fastapi-template',
        'timestamp': datetime.utcnow().isoformat(),
    }
```

## Docker: Containerization (Provider‑Agnostic)

Add a minimal Dockerfile to containerize the app using uv for installs. This keeps deployment provider‑agnostic so you can run it anywhere that accepts OCI images.

```Dockerfile
# Dockerfile (uv)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# Install uv
RUN pip install --no-cache-dir uv

# Copy project metadata and lockfile first for better build caching
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Copy the application code
COPY ./app ./app
COPY ./alembic ./alembic
COPY ./alembic.ini ./

EXPOSE 8000
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run locally:
```bash
docker build -t fastapi-template:local .
docker run --rm -p 8000:8000 --env-file .env fastapi-template:local
```

Optionally, add a simple docker‑compose for local DBs; keep provider‑specific deployment files out of this template.

### Orchestrating Local Services (Docker Compose)

Use Compose to run app + Postgres + Redis + worker locally with one command.

```yaml
# docker-compose.yml (example)
version: '3.9'
services:
  api:
    build: .
    env_file: .env
    depends_on:
      - db
      - redis
    ports:
      - '8000:8000'
  worker:
    build: .
    command: ['arq', 'app.worker.WorkerSettings']
    env_file: .env
    depends_on:
      - redis
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: app
      POSTGRES_DB: app
    ports:
      - '5432:5432'
  redis:
    image: redis:7
    ports:
      - '6379:6379'
```

This remains provider‑agnostic; swap images or add reverse proxies per deployment needs.

## Public Endpoint Security (Summary)

- Rate limiting (e.g., `slowapi`) with appropriate limits per endpoint class
- Abuse detection: suspicious user agents, SQL injection patterns, excessive request sizes
- Temporary IP blocklist on repeated violations; always log security events with context
- Prefer CDN/WAF for additional edge protection; provider choice is deployment‑specific

See `PUBLIC_ENDPOINT_SECURITY.md` for full implementation guidance and examples.

## Environment Configuration

Use `.env` for local development and map variables to `Settings` via pydantic‑settings. Example variables:
```bash
APP_NAME=fastapi-template
DEBUG=false
DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/app
REDIS_URL=redis://localhost:6379/0
```

### .env vs .envrc
- Default: `.env` (portable across tooling and CI/CD)
- Optional for developers: `.envrc` with `direnv` to auto‑load env vars in shells
- Recommendation: keep `.env` canonical; `.envrc` may source `.env` to avoid drift

Repository policy
- `.env` is git‑ignored to prevent secret leaks
- `.env.example` is committed and should be copied to `.env` for local setup

## References & Inspiration

- FastAPI official documentation (architecture, dependencies, testing)
- Community best practices repository: [zhanymkanov/fastapi-best-practices](https://github.com/zhanymkanov/fastapi-best-practices)
- Project structure discussion and alternatives: [fastapi-best-practices Issue #4](https://github.com/zhanymkanov/fastapi-best-practices/issues/4)
- Full‑Stack template by FastAPI creator (backend + React frontend): [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template)

Reverse proxy guidance
- NGINX: widely used, high‑performance reverse proxy/load balancer; portable across providers.
- Traefik: dynamic config and automatic HTTPS via ACME; popular in container‑native setups.

Template stance: keep reverse proxy choice out of template to stay provider‑agnostic. For local/staging, consider Traefik or Caddy to simplify TLS; for production, your platform (Kubernetes ingress, Cloud LB, etc.) may dictate NGINX/Traefik or managed alternatives.

Configuration stance
- Stick to `pydantic-settings` for typed configuration. Do not introduce Dynaconf unless you require advanced layered sources beyond `.env`/environment variables; even then, prefer extending `pydantic-settings` patterns to preserve Pydantic‑first workflows.

This template is intentionally minimal, focused on clarity, separation of concerns, and portability via containers.
