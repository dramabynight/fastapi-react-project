# Railway Deployment (Dockerfile-based)

This guide describes how to deploy this template to Railway using two services in one Railway project: a private FastAPI backend and a public React SSR frontend.

## Overview

- Architecture (default, SSR/BFF-first): Browser → Frontend SSR → Backend (private)
- Two services in the same Railway project:
  - Backend service: `backend/Dockerfile` (FastAPI, private networking only)
  - Frontend service: `frontend/Dockerfile` (Bun SSR on port 3000, public)

---

## Backend Service (FastAPI, private)

1) New Service → Deploy from GitHub repo → Select this repository
2) Settings → Build
   - Root Directory: `backend`
   - Dockerfile Path: `backend/Dockerfile`
3) Settings → General
   - Region (optional): choose an EU region (e.g., EU‑West) for GDPR
   - Wait for CI: enable
   - Serverless: enable (required to reduce costs)
4) Settings → Networking
   - Public Networking: disable (backend stays private)
   - Private Networking: Railway sets an internal hostname like `http://<backend-service>.railway.internal:8000`
5) Settings → Variables (minimum)
   - `APP_NAME`=fastapi-template
   - `DEBUG`=false
   - Optional: `DATABASE_URL`, `REDIS_URL`, `RATE_LIMIT_ENABLED`, `RATE_LIMIT_DEFAULT`
   - Note: In SSR mode, `CORS_ORIGINS` is not needed since the browser does not call the API directly
6) Deploy the backend service
   - IPv6 note: Railway private networking is IPv6-only. The Dockerfile runs uvicorn bound to `--host ::` so it accepts IPv6 connections. If you copy this setup to another provider with different IP family defaults, ensure the bind host matches that provider (e.g., `0.0.0.0` for IPv4-only).

---

## Frontend Service (React SSR, public)

1) New Service → Deploy from GitHub repo → Select this repository
2) Settings → Build
   - Root Directory: `frontend`
   - Dockerfile Path: `frontend/Dockerfile`
3) Settings → General
   - Region (optional): choose an EU region (e.g., EU‑West) for GDPR
   - Wait for CI: enable
   - Serverless: enable (required to reduce costs)
4) Settings → Networking
   - Public Networking: enabled (the SSR app must be reachable by browsers)
   - Port: use the provider PORT (Railway typically sets PORT=8080). Our server listens on `$PORT` (falls back to 3000 locally). If your logs show `[frontend-ssr] listening on ...:8080`, set the service Port to `8080` (or Auto) instead of 3000.
   - IPv6 note: The SSR server binds to `::` to be reachable on Railway's IPv6 private network when calling the backend internally.
5) Settings → Variables (server-only)
   - `INTERNAL_API_URL`=`http://<backend-service>.railway.internal:8000`
     - Replace `<backend-service>` with your backend service name from the Networking tab
     - Do not create `VITE_*` API host variables in this SSR setup; internal URLs must not be exposed to the browser
6) Deploy the frontend service and open its public URL; you should see the SSR Hello World page

---

## Notes

- Traefik is for local edge testing only; do not deploy Traefik to Railway (Railway provides ingress)
- SSR is the default and preferred security posture. If you temporarily switch to SPA mode, expose the backend publicly, add strict CORS, and set a public `VITE_API_URL` on the frontend. Revert to SSR as soon as feasible

---

## Troubleshooting

- Dockerfile/pyproject locations
  - Backend files live under `backend/` (e.g., `backend/Dockerfile`, `backend/pyproject.toml`)
  - Frontend files live under `frontend/` (e.g., `frontend/Dockerfile`)
  - Ensure the Railway Build settings use the correct Root Directory and Dockerfile Path per service
- Backend not reachable from frontend SSR
  - Confirm backend Public Networking is disabled and the internal hostname shows under the Backend service Networking tab
  - From the Frontend service Shell: `curl -sSf http://<backend-service>.railway.internal:8000/api/v1/health`
  - Ensure both services run with IPv6 binding (`::`) as configured in the Dockerfiles; Railway private DNS resolves to IPv6 addresses. If you adapt to a different provider, adjust binding accordingly.
- Wrong port
  - Frontend SSR must expose port `3000` in Settings → Networking
- Env vars not applied
  - Verify `INTERNAL_API_URL` is set on the Frontend service and references the backend internal hostname

---

## Optional local sanity check before first deploy

```bash
# Run tests and docker smoke tests
RUN_DOCKER_TESTS=1 just test
# Build the backend image locally (from repo root)
docker build -t fastapi-template-backend:local ./backend
# Build the frontend image locally (from repo root)
docker build -t fastapi-template-frontend:local ./frontend
```
