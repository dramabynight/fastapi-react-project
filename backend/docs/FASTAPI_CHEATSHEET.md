<!--
LLM CHEATSHEET (Enforceable Guardrails)

Purpose:
- Condensed, enforceable rule set for all backend FastAPI work. Apply these rules to
  EVERY backend prompt, edit, and PR to keep code stable, secure, and maintainable.
  Favor minimal, targeted changes with strong tests and clear logging.

Scope and structure:
- Mirrors EXACTLY the Table of Contents of the canonical Principles document:
  backend/docs/FASTAPI_PRINCIPLES.md
- Keep this file and the Principles in lockstep. When a new chapter is added to
  the Principles, add the corresponding section here with concise bullets.

Edit format:
- Use directive verbs in bullets: Always / Never / Prefer / Use / Avoid.
- Keep bullets concise, high-signal, and actionable for an LLM.
- If additional context is necessary, add a short rationale on a new line.

Change policy:
- Default to minimal code changes; add structured logs where helpful; keep tests green.
- Update this cheat sheet FIRST when introducing or revising a guardrail, then
  reflect details in backend/docs/FASTAPI_PRINCIPLES.md.
- Ensure terminology and ToC section numbering match the Principles exactly.
-->

# FastAPI Backend Cheat Sheet (LLM Guardrails)

## 1. Overview

- **Baseline Policy**: Provider-agnostic, Docker-ready, typed, async-first, minimal by default.
- **Always**: Keep the template portable; avoid provider-specific features in core.
- **Prefer**: Small, purposeful dependencies; strong typing and clear separation of concerns.
- **Avoid**: Leaking infrastructure details or secrets into the app or docs.

## 2. Project Architecture

### 2.1 Core Concept
- **Always**: Separate API endpoints, Pydantic schemas, services, and persistence models.
- **Use**: Pydantic v2 for validation/serialization; design response models for clients, not storage.
- **Prefer**: Async throughout for I/O paths; keep endpoints thin and delegate to services.
- **Avoid**: Returning ORM models directly or embedding business logic in routers.

### 2.2 Technology Stack
- **Use**: FastAPI (>= 0.116.1), Uvicorn (>= 0.30.0), Pydantic v2 (>= 2.11.7), pydantic-settings (>= 2.3.0).
- **Use**: SQLAlchemy 2.x (>= 2.0.42), Alembic (>= 1.12.0), PostgreSQL (>= 14).
- **Use**: arq (>= 0.25.0) with Redis (>= 6) for jobs/queues and caching.
- **Use**: pytest + pytest-asyncio + httpx; ruff for lint/format; Python >= 3.12.
- **Use**: uv for dependency management; Justfile for repeatable tasks.
- **Prefer**: argon2-cffi or passlib[bcrypt] for password hashing; PyJWT or python-jose for JWT.
- **Avoid**: Sync DB drivers or blocking I/O in async endpoints; untyped configuration.

## 3. Critical Principle: API Schema Separation

- **Always**: Define explicit request/response Pydantic models; never expose ORM models.
- **Use**: `response_model` on routes; `ConfigDict(from_attributes=True)` for mapping.
- **Prefer**: DTOs that match external needs; keep internal fields private.
- **Avoid**: Coupling API contracts to database schema or model attribute names.

## 4. File Structure Standards

- **Always**: Keep `app/api/v1/routes.py` as a router aggregator only; no business logic.
- **Use**: `app/core/config.py` for typed settings with a cached `get_settings()` factory.
- **Use**: Domain endpoints in `app/domains/*/routes.py`; schemas in `app/schemas/*` when not domain-local.
- **Use**: Services in `app/services/*`; DB models in `app/models/*`; small stateless helpers in `app/utils/*`.
- **Avoid**: Cross-layer imports that break separation; returning DB entities from endpoints.

### 4.1 Domain-Driven Design (DDD)
- **Prefer**: Domain packages encapsulating `models.py`, `routes.py`, `schemas.py` with clear boundaries.
- **Use**: Router aggregation in `app/api/v1/routes.py` to compose domain routers.
- **Avoid**: God modules; mixing unrelated domains; cyclic dependencies.

## 5. Dependency Injection

- **Always**: Use FastAPI `Depends` for request-scoped resources (DB session, auth, services).
- **Use**: `pydantic-settings` for configuration; cache singletons with `lru_cache()`.
- **Use**: Async SQLAlchemy 2.x engine + `async_sessionmaker`; yield `AsyncSession` via dependency.
- **Prefer**: Async-first libraries; isolate unavoidable sync calls with `anyio.to_thread.run_sync`.
- **Avoid**: Global mutable state in request paths; blocking I/O in async endpoints.

## 6. Error Handling and Validation

- **Always**: Validate inputs with Pydantic v2; define domain-specific exceptions and handlers.
- **Use**: Consistent JSON error shape (`code`/`title`/`detail` and optional `source`).
- **Prefer**: Map 404s and other domain errors with explicit handlers per exception type.
- **Avoid**: Leaking stack traces or secrets; ad-hoc error formats.

## 7. Development Workflow

- **Always**: API-first development: schema → service → endpoint → tests.
- **Use**: Type hints everywhere; async for all I/O; clear separation of layers.
- **Prefer**: Structured logs and trace IDs during development; minimal, targeted edits.
- **Avoid**: Large refactors without tests; mixing concerns in a single change.

## 8. Testing & CI/CD

- **Always**: Use pytest, pytest-asyncio, httpx; include coverage via pytest-cov.
- **Use**: Ruff for linting/formatting; GitHub Actions for CI (lint, test, coverage).
- **Prefer**: Integration tests for endpoints/services; pre-commit hooks; upload coverage (e.g., Codecov).
- **Avoid**: Merging without green tests; untested changes to core infrastructure.

## 9. Best Practices

- **Always**: Descriptive routes, proper status codes, examples in OpenAPI docs.
- **Always**: Configure CORS intentionally per environment; never log secrets.
- **Use**: Async/await for all I/O; reuse connections; cache appropriately when safe.
- **Prefer**: Consistent pagination/filtering/sorting/field selection query params.
- **Prefer**: Structured logging with `X-Request-ID`/trace ID propagation; include IDs in error bodies.
- **Prefer**: Accept-Language support and optional `?lang=` param where relevant; plan translatable storage (e.g., JSONB).
- **Prefer**: Custom observability endpoint `/api/v1/log` for structured client logs (level/context/tags/stack).
- **Avoid**: Exposing internal fields; blocking event loop; noisy or sensitive logs.

## 10. Authentication & Security

- **Always**: Secure password hashing (argon2-cffi or passlib[bcrypt]); manage secrets via env vars.
- **Use**: Provider-agnostic JWT with PyJWT/python-jose; define auth dependencies (e.g., `current_user`, `require_scopes`).
- **Prefer**: Delegate to gateway/IdP if available; scope JWT to service needs.
- **Use**: Intentional CORS; least-privilege defaults; privacy-first logs; rotate tokens appropriately.
- **Avoid**: Storing sensitive tokens client-side long-term; logging PII/credentials.

## 11. REST API Core Principles

- **Always**: Resource-based URLs; correct HTTP verbs; version under `/api/v1`.
- **Use**: Consistent status codes: 200, 201, 204, 400, 401, 403, 404, 409, 422, 429, 500.
- **Use**: Consistent error shape; include `traceId` (via `X-Request-ID`) in responses/logs.
- **Prefer**: Pagination (offset/cursor), filtering, sorting, field selection as query params.
- **Avoid**: Action verbs in URLs; undocumented query/response shapes.

## 12. Public Endpoint Security (Summary)

- **Always**: Apply rate limiting (e.g., slowapi) with sensible per-endpoint limits.
- **Use**: Abuse detection (user agent checks, injection pattern blocking, size limits).
- **Prefer**: Temporary IP blocklists on repeated violations; detailed security event logs.
- **Prefer**: CDN/WAF at the edge where applicable; keep app provider-agnostic.
- **Avoid**: Trusting client input; logging sensitive request content.

## 13. Health Endpoints

- **Always**: Provide `/api/v1/health` returning service status, name, and timestamp.
- **Use**: Lightweight, dependency-free checks; no secrets or heavy DB operations.
- **Avoid**: Blocking calls; exposing environment internals in health responses.

## 14. Docker: Containerization (Provider‑Agnostic)

- **Always**: Ship a minimal Dockerfile using `uv`; cache installs via `pyproject.toml` + `uv.lock`.
- **Use**: `uv run uvicorn app.main:app --host 0.0.0.0 --port 8000`; expose port 8000.
- **Prefer**: Slim images; separate worker image/command for arq when used.
- **Avoid**: Baking secrets into images; provider-specific base images in the template.

### 14.1 Orchestrating Local Services (Docker Compose)
- **Use**: Compose to run `api`, `worker`, `db` (Postgres), and `redis` locally.
- **Use**: `.env` for configuration; `depends_on` for service ordering; explicit port mappings.
- **Prefer**: Keep compose provider-agnostic; add reverse proxies as optional extras.
- **Avoid**: Hard-coding production credentials or hostnames in compose files.

## 15. Environment Configuration

- **Always**: Map environment to typed settings with `pydantic-settings` and cached factories.
- **Use**: `.env` as canonical; `.env.example` committed; `.env` git-ignored.
- **Prefer**: Optional `.envrc` via direnv that sources `.env` to avoid drift.
- **Avoid**: Divergent local/CI env configurations; untyped `os.environ` access.

## 16. References & Inspiration

- **Use**: FastAPI docs; `zhanymkanov/fastapi-best-practices`; FastAPI full-stack template.
- **Prefer**: NGINX or Traefik guidance as references; keep reverse proxy choice outside template.
- **Avoid**: Binding the template to a specific provider or ingress solution.
