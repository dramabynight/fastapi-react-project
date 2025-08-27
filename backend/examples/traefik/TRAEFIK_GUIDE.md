# Traefik Guide (Edge Proxy for FastAPI)

> Important: Traefik is optional and not used by default. To stay provider‑agnostic, we rely on the hosting provider’s ingress/proxy (e.g., Railway’s built‑in Cloudflare proxy) and focus on app‑layer security. If you need a WAF, prefer provider offerings or Cloudflare rather than running your own proxy. This guide is for advanced/self‑hosted scenarios only and is not required for most deployments. See the rationale in [SECURITY.md](./SECURITY.md#hosting-provider-analysis) and the section “Why We Don't Use Traefik by Default”.

This guide explains how we use Traefik as an edge layer for our FastAPI service. It documents the current local setup, how to run it, how it interacts with app-level protections, and how we test it. The goal is provider‑agnostic, production‑portable patterns with a simple local dev experience.

## Why Traefik?

- Edge security and ergonomics in front of the app:
  - TLS/HSTS and security headers (in production)
  - Broad/global edge rate limiting and in‑flight caps to protect availability
  - Routing and hostnames (public vs internal)
  - Optional IP allowlists, Basic Auth, mTLS for internal surfaces
- Clear separation of concerns: Traefik handles the door; FastAPI handles identity‑aware logic and per‑route fairness.

See the high‑level security overview in `docs/PUBLIC_ENDPOINT_SECURITY.md`.

## Current Local Setup

- File: `compose.yaml`
- Services:
  - `traefik` (Traefik v3) listening on host ports:
    - `8081` → Traefik HTTP entrypoint
    - `8090` → Traefik dashboard (insecure, local only)
  - `api` (FastAPI app) listening on `8000` inside the container
- Dynamic config provider (file): `traefik/dynamic.yml`
  - Router: `api-public` with rule `Host(api.localhost)` on entrypoint `http`
  - Service: `api` → forwards to `http://api:8000`
  - Middlewares:
    - `api-sec-headers` (HSTS+headers)
    - `api-ratelimit` (token bucket: average/burst)
    - `api-inflight` (in‑flight request cap)

Notes
- Local routing uses HTTP only for simplicity (no TLS). For production, switch entrypoints to HTTPS and enable cert resolver(s).
- The `api` service still includes Traefik labels for future label‑based setups; local routing is controlled primarily by the file provider (`traefik/dynamic.yml`).

## Quick start (local)

1) Start the stack:

```bash
docker compose up -d --build
```

2) Hit FastAPI through Traefik using the Host header:

```bash
curl -H 'Host: api.localhost' http://127.0.0.1:8081/api/v1/health
```

3) Open the Traefik dashboard (local/insecure):

```bash
open http://127.0.0.1:8090
```

4) Stop the stack:

```bash
docker compose down -v
```

Optional: add `api.localhost` to `/etc/hosts` for convenience, or always pass the `Host` header in curl/clients.

## What the dynamic config does

File: `traefik/dynamic.yml`

- Defines `api-public` router for public traffic to the API over the `http` entrypoint
- Forwards to the internal service URL `http://api:8000`
- Applies middlewares:
  - Security headers (HSTS, XSS protection, no‑sniff)
  - Edge rate limit (broad fairness)
  - In‑flight request cap (protect event loop)

These edge protections complement app‑level protections (e.g., SlowAPI decorators and auth) which remain identity‑aware and per‑route.

## Tests

- File: `tests/docker/test_traefik_routing.py`
- What it does:
  - Brings up the compose stack
  - Waits for API and Traefik to be ready
  - Requests `http://127.0.0.1:8081/api/v1/health` with `Host: api.localhost`
  - Expects HTTP 200 and a healthy JSON payload
  - Tears down the stack

Run only this test:

```bash
RUN_DOCKER_TESTS=1 just test-file tests/docker/test_traefik_routing.py
```

Run the full suite including Docker tests:

```bash
RUN_DOCKER_TESTS=1 just test
```

## Interaction with App‑Level Protections

- Edge (Traefik): broad/global fairness and availability (headers, rate limits, in‑flight caps)
- App (FastAPI): identity‑aware security (JWT/API keys), per‑route rate limits via SlowAPI, CORS, abuse heuristics
- Both layers are complementary; if one is misconfigured, the other still offers protection.

See `docs/PUBLIC_ENDPOINT_SECURITY.md` for the full security model.

## Production adaptation (reference)

For production (or closer staging):

- Switch entrypoints to HTTPS and enable ACME cert resolver:

```yaml
# traefik (static args)
- --entrypoints.https.address=:443
- --certificatesresolvers.le.acme.email=${EMAIL}
- --certificatesresolvers.le.acme.storage=/certificates/acme.json
- --certificatesresolvers.le.acme.tlschallenge=true
```

- Use `traefik-public` network shared by Traefik and app services
- Prefer hostnames like `api.${DOMAIN}` and `internal.${DOMAIN}` for public vs internal routers
- Optionally configure IP allowlists, Basic Auth, or mTLS for internal surfaces
- Consider Docker label‑based dynamic configuration for infra‑as‑code parity (samples are widely available in the official FastAPI full‑stack template and Traefik docs)

## Troubleshooting

- 404 via Traefik: check router rule (Host header), entrypoint port, and that the service URL resolves (`http://api:8000` should be reachable from Traefik)
- Router not visible in the dashboard: ensure the file provider is mounted (`./traefik:/etc/traefik/dynamic`) and Traefik logs show the file provider loaded
- App reachable directly but not via Traefik: verify `Host` header and router rule, and ensure both services are on the same Docker network

## References

- Traefik v3 docs
- FastAPI full‑stack template (Traefik usage patterns)
- `docs/PUBLIC_ENDPOINT_SECURITY.md` for our defense‑in‑depth overview
