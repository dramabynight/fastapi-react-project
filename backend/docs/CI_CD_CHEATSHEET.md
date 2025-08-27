# 🧪 Testing Framework Documentation

> Purpose: This document is project-specific and describes exactly how we test this repository (commands, tools, structure, expectations). For general, reusable CI/CD guidance (provider-agnostic), see `backend/docs/CI_CD_SETUP.md`.

Navigation: [Main README](../../README.md) | [CI/CD Setup](./CI_CD_SETUP.md) | Testing Guide (this file)

---

## ⚡ Quick Start - Run Tests Now

### Everything (recommended)
```bash
./test-all.sh
```
- Runs backend lint + tests (pytest + coverage)
- Runs frontend ESLint + TypeScript + unit/integration (Vitest) + E2E (Playwright)
- Prints a concise summary

### Frequently used commands
```bash
# Backend
cd backend && uv run pytest -v
dcd backend && uv run pytest --cov=app --cov-report=term-missing   # focused coverage on app/
cd backend && uv run ruff check .

# Frontend
cd frontend && bun run lint
cd frontend && bun run type-check
cd frontend && bunx vitest run --coverage
cd frontend && bunx playwright test

# One-shot unified script (root)
./test-all.sh

# Justfile shortcuts (root)
just test          # conventional test target if defined
just quality       # lint/format if defined
just backend       # backend dev server (see README)
just frontend      # frontend dev server (see README)
```

---

## 📊 Current Test Status (baseline)
- Backend: health + liveness/readiness + rate limiting, plus optional Docker/Traefik integration tests (skipped unless `RUN_DOCKER_TESTS=1`).
- Frontend: minimal sample Vitest unit test; one Playwright E2E spec against `server.ts`.
- Quality: ESLint (frontend) + Ruff (backend) + TypeScript checks (frontend).

Notes:
- Backend coverage is printed in the terminal. For meaningful numbers, prefer `--cov=app` scopes.
- Frontend coverage is reported by Vitest (v8 provider). E2E is not counted toward unit/integration coverage.

---

## 📦 Testing Strategy Overview

Testing pyramid
```
    🏔️ E2E Tests (Playwright)
      - Full user workflows
      - Cross-browser sanity

  🧱 Integration Tests (React Testing Library + FastAPI TestClient)
    - Component interactions and API integration

🏗️ Unit Tests (Vitest + pytest)
  - Components and utilities
  - Business logic and API endpoints
```

---

## 🎯 Frontend Testing Stack
- Vitest (unit/integration; jsdom env)
- React Testing Library
- Playwright (E2E)
- @testing-library/jest-dom (matchers; via `vitest` entry)
- TypeScript type checks
- ESLint (flat config)

Structure
```
frontend/
├── src/
│   └── App.test.tsx
├── __tests__/
│   └── setup.ts
├── e2e/
│   └── app.spec.ts
├── vitest.config.ts
├── playwright.config.ts
└── eslint.config.js
```

Common tasks
```bash
# Unit / integration
cd frontend && bunx vitest run --coverage

# E2E
cd frontend && bunx playwright install --with-deps   # first time
cd frontend && bunx playwright test

# Quality
cd frontend && bun run lint
cd frontend && bun run type-check
```

---

## 🐍 Backend Testing Stack
- pytest
- pytest-asyncio
- httpx (ASGITransport/TestClient)
- pytest-cov (coverage)
- Ruff (lint)

Structure (selected)
```
backend/
├── tests/
│   ├── test_health.py
│   ├── test_rate_limit.py
│   ├── docker/
│   │   ├── test_docker_container.py        # skipped unless RUN_DOCKER_TESTS=1
│   │   └── test_traefik_routing.py         # skipped unless RUN_DOCKER_TESTS=1
│   └── scripts/
│       └── health_check.py
└── pyproject.toml                           # pytest + ruff config
```

Common tasks
```bash
# Install once (with dev extras)
cd backend && uv sync --extra dev

# Run tests
cd backend && uv run pytest -v
cd backend && uv run pytest --cov=app --cov-report=term-missing

# Lint
cd backend && uv run ruff check .
```

---

## 🪝 Pre-commit Integration
Local hooks are configured in `.pre-commit-config.yaml`:
- Backend: health check script, pytest, Ruff
- Frontend: quick type-check, ESLint, lightweight build/dev probe

Manual run
```bash
pre-commit run --all-files
```

---

## ✍️ How to Write Tests (project conventions)
- Test names must follow: `<method>_<scenario>_<expectedOutcome>`
  - Also called UnitOfWork_StateUnderTest_ExpectedBehavior
  - Example (backend, pytest):
```python
async def get_user_when_not_found_returns_404() -> None:
    # Arrange / Act / Assert
    ...
```
  - Example (frontend, Vitest):
```ts
it('getUser_whenNotFound_returns404', async () => {
  // Arrange / Act / Assert
})
```
- Structure tests using AAA (Arrange, Act, Assert)
- Keep unit/integration tests deterministic; mock external I/O (e.g., MSW for frontend, ASGITransport for backend)
- Reserve cross-service and real network for Playwright E2E

See also: `.cursor/rules/test-fixing-principles.mdc`.

---

## 📈 Coverage & Reporting (local)
- Backend: `uv run pytest --cov=app --cov-report=term-missing`
- Frontend: `bunx vitest run --coverage`
- Unified: `./test-all.sh`

Planned (per CI/CD Setup):
- Upload coverage artifacts (backend XML, frontend lcov) to a reporting service (e.g., Codecov)
- Add PR diff coverage and status checks

---

## 🧭 Why CI/CD Setup is a separate, strategic document
`CI_CD_SETUP.md` is provider-agnostic and reusable across projects. It describes the staged path from local testing → pre-commit → CI on main/PRs → advanced deployment workflows. This `TESTING.md` focuses on what exists here today (structure, tools, and commands) and how to use it effectively.

---

## 🎯 End Goal for a solid pipeline (target state)
- Fast, deterministic unit/integration tests for both backend and frontend
- Reliable E2E flows with Playwright
- Typed and linted codebases with enforced thresholds in CI
- Coverage uploads and PR diff coverage gates
- Caching and selective execution for efficient CI runtimes

Happy testing! 🎉
