# Authentication Guide

This guide explains how to add end-user authentication to the template in a provider-agnostic way, with a first iteration that prioritizes the leanest possible integration using Neon Auth. It is written so a developer or an LLM can implement the steps safely and incrementally.

- Read alongside `backend/docs/SECURITY.md` for app-layer security context (JWTs, headers, rate limiting, CORS).
- The default goal: provider-agnostic design with minimal vendor lock-in.
- First iteration: Neon Auth (beta), minimal effort, no local JWT signature verification.

## Key decisions

- We aim to be provider agnostic (AWS/Azure/Railway and Postgres variants like Neon, Cosmos Postgres, Supabase Postgres).
- We will start with a Neon-first integration that is extremely lean:
  - We will not locally verify Neon-issued JWT signatures in v1.
  - Instead, the backend will trust Neon Auth by validating tokens via Neon’s server endpoint (remote validation) on protected requests.
  - This avoids local JWKS, signature verification, and cryptography boilerplate in the first iteration.
- A later iteration (optional) will add our own API JWT (token exchange) for stronger provider-agnostic control, while still leveraging upstream identity.
- A possible future iteration (not currently planned) may add Supabase Auth with similar patterns.

Note: Trusting the provider endpoint still means we validate tokens — we just do so remotely (provider-side) rather than locally verifying signatures. This is leaner to ship initially, at the cost of an extra network call.

## Auth modes and providers

Environment variables control the mode and provider.

- `AUTH_PROVIDER`: `local` | `neon` | `supabase` (future)
- `AUTH_MODE`:
  - `neon_passthrough` (Default for v1): Accept a Neon token on each request; validate by calling Neon’s verification endpoint server-to-server. No local JWT verification.
  - `exchange` (Optional v2): Accept a provider token once, verify (remotely or via JWKS), then mint our own short-lived API JWT for all subsequent requests.
  - `local` (Optional): FastAPI OAuth2 password flow with PyJWT per the official tutorial.

Recommended headers policy across modes: Bearer tokens in the `Authorization` header. Avoid cookies for simplicity in this template.

See `backend/docs/SECURITY.md` for general JWT/CORS/headers guidance.

## SSR/BFF security alignment

We follow the SSR/BFF-first policy from `SECURITY.md`:

- Backend API is not exposed to the browser in production. The browser talks only to the React SSR server.
- The SSR server calls the backend over private networking using `INTERNAL_API_URL`.
- Every SSR→API request must include the special `X-Internal-Key` header. The backend rejects requests without the correct key.
- Never ship the internal key to the browser; keep it server-only.
- Do not expose a public `VITE_API_URL` in production. If SPA mode is needed temporarily, strictly configure CORS and remove it afterward.

All examples below assume SSR-only access to the API and the presence of the `X-Internal-Key` header.

## First iteration: Neon Auth (beta), minimal effort

### Summary
- Frontend: Use Neon’s React SDK to sign in (Google/GitHub/Microsoft and email/credentials flows). Obtain an access token/session from Neon.
- Backend (AUTH_MODE=neon_passthrough):
  - For protected routes, read `Authorization: Bearer <neon-token>`.
  - Call Neon’s validation/userinfo endpoint server-to-server on each request to confirm the token is valid and fetch the user profile/claims.
  - If valid, map claims → an application user model (and optionally upsert a record in our DB). Proceed with the request.

This keeps initial code small and avoids local cryptography.

### Backend implementation sketch (v1, passthrough)

- Config (example):
  - `AUTH_PROVIDER=neon`
  - `AUTH_MODE=neon_passthrough`
  - `NEON_AUTH_BASE_URL` (provider base URL)
  - `NEON_AUTH_PROJECT_ID` (if required by the SDK)
  - Optional: `NEON_SERVER_API_KEY` for server-side validation endpoints if needed

- FastAPI dependency (conceptual):

```python
# app/auth/dependencies.py (sketch)
import httpx
from fastapi import Depends, Header, HTTPException

NEON_VERIFY_URL = "https://auth.neon.tech/oauth/userinfo"  # Example; use provider docs

async def get_current_user_neon_passthrough(
    authorization: str | None = Header(None)
):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")

    token = authorization.split(" ", 1)[1]

    # Minimal v1: remote validation via Neon endpoint
    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.get(
            NEON_VERIFY_URL,
            headers={"Authorization": f"Bearer {token}"},
        )
    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid token")

    identity = resp.json()  # contains sub/email/provider, etc. per Neon docs

    # Map to internal user model; optionally upsert in DB here
    # Example: return {"user_id": identity["sub"], "email": identity.get("email")}
    return identity
```

- Router usage:

```python
# some_router.py (sketch)
from fastapi import APIRouter, Depends
from app.auth import require_internal_api_key
from app.auth.dependencies import get_current_user_neon_passthrough

router = APIRouter(prefix="/api/v1", dependencies=[Depends(require_internal_api_key)])

@router.get('/me')
async def who_am_i(user = Depends(get_current_user_neon_passthrough)):
    return {"user": user}
```

Notes:
- Replace `NEON_VERIFY_URL` with the actual Neon Auth verification/userinfo endpoint from the docs.
- If Neon provides a management/validation SDK, prefer it for better DX and built-in retries.
- Add basic caching of validation responses if needed to reduce provider round-trips.

### Frontend implementation sketch (React)

- Use the Neon Auth React SDK for sign-in UI and token handling. After login, attach the bearer token to API requests.

```ts
// src/auth/client.ts (sketch)
export async function apiFetch(path: string, neonAccessToken: string, init: RequestInit = {}) {
  const headers = new Headers(init.headers || {})
  headers.set('Accept', 'application/json')
  headers.set('Authorization', `Bearer ${neonAccessToken}`)
  return fetch(`/api/v1${path}`, { ...init, headers })
}
```

- For SSR/BFF setups, keep tokens server-side and forward them on internal fetches only.

```ts
// frontend/server.ts (sketch)
const INTERNAL_API_URL = process.env.INTERNAL_API_URL || 'http://backend.internal:8000'
const INTERNAL_API_KEY = process.env.INTERNAL_API_KEY || ''

export async function serverFetch(path: string, neonAccessToken: string, init: RequestInit = {}) {
  const headers = new Headers(init.headers || {})
  headers.set('Accept', 'application/json')
  headers.set('Authorization', `Bearer ${neonAccessToken}`)
  if (INTERNAL_API_KEY) headers.set('X-Internal-Key', INTERNAL_API_KEY)
  return fetch(`${INTERNAL_API_URL}/api/v1${path}`, { ...init, headers })
}
```

### End-to-end request flow (passthrough)

1. Browser → SSR: User signs in via Neon React SDK (e.g., Google/email). SSR obtains/stores the Neon access token server-side.
2. SSR → Backend: SSR calls the backend with `Authorization: Bearer <neon-token>` and `X-Internal-Key: <server-secret>`.
3. Backend → Neon: Backend validates the Neon token via Neon’s validation/userinfo endpoint.
4. Backend: If valid, maps claims and proceeds with the request (no API JWT minted in v1).
5. Response bubbles back SSR → Browser.

## Optional later: token exchange (provider-agnostic)

In a later iteration we may add a provider-agnostic mode where the backend mints its own short-lived API JWT after verifying Neon’s token. This keeps roles/scopes stable across providers.

- Flow:
  1) Frontend logs in with Neon and gets a Neon token.
  2) Frontend POSTs to `/auth/login` with the Neon token.
  3) Backend verifies Neon identity (via Neon endpoint or JWKS), upserts user, and issues our API JWT (e.g., 15-minute TTL).
  4) Subsequent requests use our API JWT.

- Env example:
  - `AUTH_PROVIDER=neon`
  - `AUTH_MODE=exchange`
  - `JWT_SECRET` (HS256 for simplicity in template) and `ACCESS_TOKEN_EXPIRE_MINUTES`

- Minimal endpoint sketch:

```python
# app/auth/routes.py (sketch)
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix='/auth')

@router.post('/login')
async def login_with_neon_token(token: str):
    # 1) Verify Neon token (remote validation via endpoint or JWKS-based verification)
    # 2) Upsert user in our DB
    # 3) Create our short-lived API JWT and return it
    return {"access_token": "<our-api-jwt>", "token_type": "bearer"}
```

- Protected dependency switches to verifying our token in `exchange` mode.

This “token exchange” pattern is a standard OAuth 2.0 approach (RFC 8693). It allows easy swapping of providers later without changing downstream authorization code.

## Supabase (future, not planned for v1)

- We can add `AUTH_PROVIDER=supabase` later with the same two modes:
  - `supabase_passthrough`: validate tokens through Supabase server endpoint (no local verification).
  - `exchange`: verify and mint our own API JWT.
- React side uses `@supabase/supabase-js` to sign in; backend mirrors the Neon flow but with Supabase endpoints.

## Roles and scopes

- Keep a simple internal user table for minimal metadata (id, provider, external_id, email, role, timestamps) when needed.
- When `AUTH_MODE=exchange`, encode roles/scopes into our API JWT and use FastAPI’s OAuth2 scopes for authorization checks.
- When `AUTH_MODE=neon_passthrough`, perform role mapping at request time from the provider claims or from our DB record if we upsert on first login.

## Environment variables (template)

Add these to `.env.example` and provider-specific deployment docs:

```bash
# Auth core
AUTH_PROVIDER=neon
AUTH_MODE=neon_passthrough  # neon_passthrough | exchange | local

# Neon
NEON_AUTH_BASE_URL=https://auth.neon.tech
NEON_AUTH_PROJECT_ID=
NEON_SERVER_API_KEY=

# Token exchange (when enabled)
JWT_SECRET=change-me
ACCESS_TOKEN_EXPIRE_MINUTES=15

# SSR/BFF internal networking
INTERNAL_API_URL=http://backend.internal:8000
INTERNAL_API_KEY=your-strong-api-key-here
```

Use single quotes in shell commands to avoid quoting issues.

## Testing checklist

- Passthrough mode (Neon):
  - [ ] Requests with missing/invalid bearer token get 401.
  - [ ] Valid token triggers a server-side call to Neon validation endpoint; 200 OK when valid.
  - [ ] Rate limit auth endpoints per `SECURITY.md`.
  - [ ] SSR→API requests without correct `X-Internal-Key` are rejected with 403.
- Exchange mode:
  - [ ] `/auth/login` accepts a Neon token and returns our API JWT.
  - [ ] Protected endpoints accept our API JWT and reject expired/invalid tokens.
- SSR/BFF:
  - [ ] Backend is reachable privately from frontend server; no public API host in the browser by default.
  - [ ] Internal key is not present in client-side bundles and never sent by the browser.

## Comparison and rationale

We prioritize shipping quickly with Neon Auth while leaving a clear path to a provider-agnostic token exchange later. This table summarizes the trade-offs:

### Capability comparison

| Task | Build yourself (FastAPI) | Supabase Auth | Neon Auth (beta) |
|------|---------------------------|---------------|------------------|
| Google Cloud OAuth app & redirect URIs | You | You | You |
| OAuth UI/redirect/callback & token exchange | You | Provider handles | Provider handles |
| Verify upstream ID token | You | You (verify Supabase JWT) | You (via Neon validation endpoint in v1; via JWKS later) |
| Mint your own API JWT | Optional but recommended | Optional but recommended | Optional but recommended |
| User record & roles | You | Supabase users + your mapping | DB-synced `neon_auth.users_sync` + your mapping |
| Extras (refresh, revocation, multi-IdP aggregation) | You | Largely handled | Largely handled |

### When to pick which

- You build it yourself if you want zero IdP coupling and full control, and you’re comfortable owning OAuth security details.
- Supabase Auth if you want quick social logins + mature SDKs, and you’ll still issue a first-party API JWT to keep your backend portable.
- Neon Auth (beta) if you want a Postgres-first approach and users auto-synced into your Neon DB (great for SQL joins or RLS), while keeping the option to issue your own API JWT later. Mind the beta status.

### Is accepting Neon tokens directly secure?

Yes — provided you validate them correctly. In v1 we do remote validation by calling Neon’s verification endpoint rather than verifying signatures locally. This is standard in OIDC-consumer apps that rely on a provider’s userinfo/verification endpoint. For a later iteration, add local JWKS-based verification or token exchange for stronger portability.

### Why adding token exchange later is straightforward

- Keep your API accepting either `Authorization: Bearer <neon-token>` or `Authorization: Bearer <our-api-token>` during transition.
- Gradually update the frontend to call `/auth/login` after Neon sign-in and use our API JWT.
- If using Neon RLS, you can still forward the Neon token to DB calls that need DB-level auth, independent of your API JWT.

## Implementation notes for the template

- Keep the provider-specific logic inside `app/auth/providers/` and select via env vars.
- Keep a single `get_current_user` dependency that switches behavior by `AUTH_MODE`.
- Prefer SSR/BFF networking defaults in production (see `SECURITY.md`).
- Add small, well-placed debug logs around auth decisions to aid troubleshooting.
- Minimal code first; refactor to token exchange only when you need stronger provider neutrality or multi-provider support.

---

Appendix: references
- FastAPI OAuth2 with JWT tutorial (official) — see examples copied in `SECURITY.md` and the Advanced Guide for scopes.
- Neon Auth docs — React SDK, server validation endpoints, user sync table `neon_auth.users_sync`.
- Supabase Auth docs — `@supabase/supabase-js` for React.
