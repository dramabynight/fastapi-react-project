# FastAPI & React Full-Stack Template

A provider-agnostic, full-stack template featuring a FastAPI backend and a React frontend. Both services are containerized with Docker for easy, reproducible deployments and local development. This template is built on modern best practices with a focus on performance, security, and developer experience.

### Tech Stack

#### Backend Technologies
- ✅ Python 3.13+ — track latest CPython features/perf.
- ✅ FastAPI — async‑first, typed APIs; see [FastAPI Principles](./backend/docs/FASTAPI_PRINCIPLES.md).
- ✅ Pydantic v2 — fast validation/serialization with modern APIs.
- ✅ Uvicorn — standard ASGI server.

#### API Design & Architecture
- ✅ REST over HTTP — chosen over GraphQL for deterministic contracts and simple HTTP caching; versioned under `/api/v1` ([REST API Principles](./backend/docs/REST_API_PRINCIPLES.md)).
- 🔄 WebSockets — optional for real‑time; add when a concrete use‑case appears.
- 🔄 GraphQL — consider for complex client composition/schema federation.
- 🔄 Webhooks — planned pattern for outbound integrations.
- 🔄 MCP — not in scope yet.

#### Admin Interface
- 🔄 Starlette‑Admin — preferred admin framework; integrate when needed ([Starlette Admin Principles](./backend/docs/STARLETTE_ADMIN_PRINCIPLES.md)).

#### Databases & Persistence
- ✅ PostgreSQL — reliable RDBMS; local and managed providers supported.
- ✅ SQLAlchemy 2.x — ORM/queries; async engine and JSONB support.
- 🔄 pgvector (Postgres extension) — preferred vector storage if vector search is needed.
- 🔄 Prisma — alternative if adopting a Node backend (not planned here).

#### Background Tasks & Messaging
- ✅ arq on Redis — async jobs; simple deployment.
- 🔄 Celery + Celery Beat — first alternative for scheduled tasks; heavier but mature.
- 🔄 NATS — preferred over Kafka when we need high‑throughput eventing.
- 🔄 Kafka — too heavy for our scope; listed for completeness.

#### Frontend Technologies
- ✅ React 19 — current stable APIs.
- ✅ TypeScript 5 — strict typing throughout.
- ✅ Vite — fast dev/build aligned with TS/ESM.
- ✅ TanStack Router (and TanStack Start for SSR) — chosen over React Router/Next; standard routing policy ([Frontend Principles](./frontend/docs/REACT_FRONTEND_PRINCIPLES.md)).
- ✅ Tailwind CSS v4 — styling policy; utility‑first with tokens in `@theme`.
- ✅ shadcn/ui + Radix UI — use selectively for a11y/perf‑critical components; Tailwind‑first by default.
- ✅ i18n (react‑i18next) — language detection, URL param persistence (`lng`); backend aligns via `Accept-Language`.
- ✅ State management policy — Local state → URL state (Router) → TanStack Query (server state) → Zustand (cross‑route UI). Never store server data in global stores.

#### CI/CD & Testing
- ✅ Pre‑commit + `./test-all.sh` — unified local checks.
- ✅ Backend: pytest + httpx + coverage; Ruff lint.
- ✅ Frontend: Vitest + React Testing Library; Playwright; ESLint; TypeScript checks (chosen over Jest/Cypress).
- 🔄 GitHub Actions — pipeline to be expanded (see [CI/CD Principles](./backend/docs/CI_CD_PRINCIPLES.md)).

#### Security & Observability
- ✅ Rate limiting (SlowAPI), strict security headers (HSTS, X-CTO, XFO), `X-Request-ID` propagation; abuse detection and size limits (see [Security Principles](./backend/docs/SECURITY_PRINCPLES.md)).
- ✅ Cookieless JWT policy (Authorization header) for API auth; no CSRF for header‑based flows; strict CORS allowlist.
- 🔄 `/api/v1/log` structured logging endpoint + trace‑aware error shape — planned per frontend logging guidance.
- ✅ SSR/BFF topology by default — browser does not call API directly; frontend server calls backend over private networking for an extra security layer.

#### Containers & Orchestration
- ✅ Dockerfiles for backend/frontend — provider‑agnostic images.
- ✅ Compose — local app + services; optional DB/Redis.
- 🔄 Reverse proxy / WAF — provider‑specific; prefer Cloudflare (cost‑effective). Traefik optional, not default.

#### Development Workflow
- ✅ Justfile targets — preferred over Makefile for cross‑platform DX.

#### Package Management & Runtime
- ✅ Backend: uv — deterministic, fast installs with `uv.lock` (chosen over pip/pip‑tools).
- ✅ Frontend: bun — fast runtime/PM (chosen over npm/pnpm/yarn).

## Documentation

The documentation is structured to guide you from high-level principles to specific implementations.

### Core Architecture - Start Here

These two documents are essential for understanding the project's architecture and philosophy.

-   **[Backend: FastAPI Principles](./backend/docs/FASTAPI_PRINCIPLES.md)**: Core principles for the backend architecture, file structure, and technology stack.
-   **[Frontend: React Principles](./frontend/docs/REACT_FRONTEND_PRINCIPLES_UPDATED.md)**: Core principles for the React frontend, including our choices for routing, state management, styling, and performance.

### Key Guides

-   **[Security Guide](./backend/docs/SECURITY.md)**: A comprehensive guide to our security architecture, from the edge to the application layer.
-   **[CI/CD Setup](./backend/docs/CI_CD_SETUP.md)**: A detailed guide for setting up CI/CD pipelines.
-   **[Docker Testing Guide](./backend/docs/DOCKER_TESTING_GUIDE.md)**: How to build and test the services locally using Docker.
-   **[REST API Principles](./backend/docs/REST_API_PRINCIPLES.md)**: In-depth principles for designing clean and consistent RESTful APIs.
-   **[Starlette Admin Guide](./backend/docs/STARLETTE_ADMIN.md)**: A guide for the integrated admin interface for backend management.

### Tooling & Optional Guides

-   **[Justfile Usage](./backend/docs/JUSTFILE_USAGE.md)**: How to use the `Justfile` task runner for a better developer experience.
-   **[Traefik Guide (Optional)](./backend/docs/TRAEFIK_GUIDE.md)**: An optional guide for using Traefik as an edge proxy (not used by default).

### CI/CD Framework

- ✅ Foundation: Pre-commit hooks + unified testing script + coverage reporting
- ✅ Backend: pytest + FastAPI TestClient/httpx ASGITransport + Ruff + coverage
- ✅ Frontend: Vitest + React Testing Library + Playwright + TypeScript type-checks
- ✅ Quality: TypeScript checks, coverage reports, local automated validation
- 🔄 GitHub Actions: Comprehensive CI/CD pipeline implementation pending (see CI/CD Setup)

Run all tests in one command:

```bash
./test-all.sh
```

For full details, see `backend/docs/CI_CD_SETUP.md`.

## Quick Start (Local)

### Backend (FastAPI)

1.  **Environment Setup**
    - Create `backend/.env` with minimal values (example):
      ```bash
      cat > backend/.env << 'EOF'
      APP_NAME=fastapi-template
      DEBUG=false
      CORS_ORIGINS=http://127.0.0.1:3000
      RATE_LIMIT_ENABLED=false
      RATE_LIMIT_DEFAULT=60/minute
      # Generate a secure internal API key for SSR communication
      INTERNAL_API_KEY=$(openssl rand -hex 32)
      # Optional
      DATABASE_URL=
      REDIS_URL=
      EOF
      ```
    - **Note**: The `INTERNAL_API_KEY` is used for secure communication between your frontend SSR and backend services. Keep this value secure and consistent across both services.
2.  **Run Locally (hot reload)**
    ```bash
    just backend        # or: just dev  /  (cd backend && just dev)
    # Backend → http://127.0.0.1:8000
    ```
3.  **Run Tests / Quality**
    ```bash
    just test           # or: (cd backend && just test)
    just quality        # lint + format
    ```

### Frontend (React + Vite)

1.  **Environment Setup**
    - SSR internal wiring (optional now, recommended for Railway):
      - Create `frontend/.env` with (example):
        ```bash
        INTERNAL_API_URL=http://fastapi-template.railway.internal:8000
        # Use the same INTERNAL_API_KEY from your backend/.env
        INTERNAL_API_KEY=your-generated-api-key-here
        ```
      - Note: use your actual backend internal host name in Railway (Networking tab). Do not expose this value to the browser. The `INTERNAL_API_KEY` must match the one configured in your backend service.
2.  **Run Locally (dev server)**
    ```bash
    just frontend       # or: just dev-frontend  /  (cd frontend && just dev)
    # Frontend → http://127.0.0.1:3000
    ```
3.  **Build / Preview**
    ```bash
    just frontend-build
    just frontend-preview
    ```

### Docker (Production-like local)

```bash
just docker-up
# Backend API Health Check: http://127.0.0.1:8000/api/v1/health
# Frontend Hello World:     http://127.0.0.1:3000

just docker-down
```

## Deploy to a Provider of Your Choice

Both the frontend and backend services are containerized with Docker, which makes them easy to deploy to any provider that supports containers, such as Azure and GCP.

### Provider networking note (IPv6 on Railway)

- Our default container settings are tuned for Railway private networking, which is IPv6-only inside the project network:
  - Backend (uvicorn) binds to IPv6 host `::`.
  - Frontend (Bun SSR) binds to IPv6 host `::`.
- This works out of the box on Railway. If you deploy to a provider where private networking is IPv4-only (or dual-stack behaves differently), you may need to adjust the bind host to `0.0.0.0` and/or expose appropriate ports. Keep this in mind when adding new providers (Azure, GCP, AWS): verify private networking IP family and update bind addresses accordingly.

### Internal API Key Setup

Before deployment, you need to generate a secure internal API key for communication between your frontend and backend services:

```bash
# Generate a secure 64-character hex string
openssl rand -hex 32
```

This key must be:
- Set as `INTERNAL_API_KEY` in your backend service environment variables
- Set as `INTERNAL_API_KEY` in your frontend service environment variables
- Kept secret and consistent across both services

### Railway Deployment

Our first documented deployment guide is for Railway. See detailed steps in:

-   [`deployments/railway/README.md`](./deployments/railway/README.md)

Quick note: On Railway, create two services from this repo — one pointing to `backend/Dockerfile` (API) and one to `frontend/Dockerfile` (React). Set the `INTERNAL_API_KEY` environment variable on both services with the same generated key. The backend uses private networking, while the frontend is public. Traefik is not required on Railway; it provides ingress by default.

## Known Issues & Setup Troubleshooting

This section documents common issues encountered when setting up the repository on new systems, especially macOS.

### Missing Development Tools

- **`uv` not installed**: Install via `curl -LsSf https://astral.sh/uv/install.sh | sh` and add to PATH with `source $HOME/.local/bin/env`
- **`bun` not installed**: Install via `curl -fsSL https://bun.sh/install | bash` and restart shell
- **`just` not installed**: Install via `brew install just` (macOS) or see [just installation docs](https://github.com/casey/just#installation)

### Environment Configuration Issues

- **Missing `.env` files**: The repository doesn't include `.env.example` files. Create them manually:
  - **Backend**: Use the example in the Quick Start section, ensuring `CORS_ORIGINS` is a JSON array: `["http://127.0.0.1:3000"]`
  - **Frontend**: Set `INTERNAL_API_URL=http://127.0.0.1:8000` and use the same `INTERNAL_API_KEY` as backend
- **CORS configuration format error**: Use JSON array format `CORS_ORIGINS=["http://127.0.0.1:3000"]`, not plain string `CORS_ORIGINS=http://127.0.0.1:3000`
- **API key mismatch**: Ensure the same `INTERNAL_API_KEY` is used in both backend and frontend `.env` files

### Apple Silicon (M1/M2) Compatibility Issues

- **Rollup native binary missing**: Frontend may fail with "Cannot find module @rollup/rollup-darwin-x64" error
  - **Root cause**: Rollup's native binaries don't work correctly with Node.js on Apple Silicon
  - **Solution**: Use bun runtime instead of Node.js for Vite:
    - Update `frontend/package.json`: change `"dev": "vite"` to `"dev": "bunx --bun vite"`
    - Or run directly: `bunx --bun vite --port 3000`
  - **Alternative fix** (if needed): `cd frontend && bun add @rollup/rollup-darwin-arm64 @rollup/rollup-darwin-x64`
  - If issue persists: `rm -rf node_modules bun.lockb && bun install`

### Development Workflow Issues

- **Dependencies not auto-installed**: You must manually install dependencies:
  - **Backend**: `cd backend && uv sync`
  - **Frontend**: `cd frontend && bun install`
- **Virtual environment not auto-activated**: The Python virtual environment doesn't activate automatically when opening terminal
  - **Solution**: Run `source $HOME/.local/bin/env` or use `uv run` prefix for commands
- **Services don't start**: Use the correct commands:
  - **Backend**: `just backend` or `cd backend && just dev`
  - **Frontend**: `just frontend` or `cd frontend && just dev`

### Service Testing & Authentication

- **Backend health check fails**: The `/api/v1/health` endpoint requires authentication
  - **Expected response**: `{"detail":"Invalid or missing internal API key"}` (this means it's working)
  - **Authenticated test**: `curl -H "X-Internal-API-Key: YOUR_KEY_HERE" http://127.0.0.1:8000/api/v1/health`
- **Frontend not responding**: Check if Vite is actually running on port 3000
  - **Debug**: Check `lsof -i :3000` and look for Node.js/Bun processes

### Quick Setup Checklist

When setting up on a new system, run these commands in order:

```bash
# 1. Install tools (macOS)
curl -LsSf https://astral.sh/uv/install.sh | sh
curl -fsSL https://bun.sh/install | bash
brew install just

# 2. Restart terminal or source PATH
source $HOME/.local/bin/env
exec $SHELL

# 3. Install dependencies
cd backend && uv sync
cd ../frontend && bun install

# 4. Create environment files (see Quick Start section)
# 5. Fix Apple Silicon frontend issue (if needed)
cd frontend
# Update package.json: "dev": "vite" → "dev": "bunx --bun vite"

# 6. Start services
just backend    # in one terminal
just frontend   # in another terminal (or: cd frontend && bun run dev)
```

If you encounter other issues not listed here, please check the project's GitHub Issues or create a new issue with your system details.
