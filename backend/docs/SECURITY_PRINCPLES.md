# SECURITY Guide

## Table of Contents

1. [Introduction & Design Philosophy](#introduction--design-philosophy)
   - What is this about? High-level goals, principles, and architecture layers.
2. [Defense in Depth Hierarchy](#defense-in-depth-hierarchy)
   - What is this about? Multi-layer security model, from edge to app.
3. [Hosting Provider Analysis](#hosting-provider-analysis)
   - What is this about? Provider-agnostic recommendations, including why we avoid Traefik by default and when optional setups make sense.
4. [Security Architecture Overview](#security-architecture-overview)
   - What is this about? Diagram and flow of requests through public vs. internal endpoints.
5. [App-Layer Security Controls](#app-layer-security-controls)
   - What is this about? Prioritized protections implemented directly in FastAPI (e.g., rate limiting, auth)—grouped by priority and mapped to public/internal layers.
     - High Priority Controls
       - [JWT Authentication](#jwt-authentication-high) (Public/Internal: Secure user login with OAuth2 and tokens)
       - [CORS Policy](#cors-policy-high) (Public: Restrict cross-origin requests)
       - [Security Headers](#security-headers-high) (Public/Internal: Browser hardening headers)
       - [Error Model & Trace ID](#error-model--trace-id-high) (Public/Internal: Consistent errors with traceable IDs)
       - [XSS & CSP](#xss--csp-high) (Public: Prevent script injection via Content Security Policy)
     - Medium Priority Controls
       - [OAuth2 Scopes & Authorization](#oauth2-scopes--authorization-medium) (Internal: Role-based access and IDOR prevention)
       - [Fetch Metadata Protections](#fetch-metadata-protections-medium) (Public: Validate browser request context)
       - [File Upload Security](#file-upload-security-medium) (Public: Safe handling of uploads)
       - [Webhook Security](#webhook-security-medium) (Public: Verify external service calls)
       - [Secrets & Logging Redaction](#secrets--logging-redaction-medium) (Internal: Protect sensitive data in logs)
       - [Dependency & Container Scanning](#dependency--container-scanning-medium) (App-Wide: Detect vulnerabilities in code/images)
     - Low Priority Controls
       - [WebSockets Security](#websockets-security-low) (Public: Secure real-time connections)
       - [MFA & Password Reset](#mfa--password-reset-low) (Public: Stronger auth and recovery)
       - [SBOM & Provenance](#sbom--provenance-low) (App-Wide: Dependency bills of materials)
6. [Public Endpoints Security](#public-endpoints-security)
   - What is this about? Protections for internet-facing APIs (integrates with high/medium controls above).
     - [App Layer Rate Limiting](#app-layer-rate-limiting)
     - [Abuse Detection Patterns](#abuse-detection-patterns)
     - [IP Blocking System](#ip-blocking-system)
7. [Internal Endpoints Security](#internal-endpoints-security)
   - What is this about? Isolation for admin/sensitive ops (integrates with high/medium controls above).
     - [Network Isolation](#network-isolation)
     - [Authentication Guards](#authentication-guards)
8. [Implementation Guide](#implementation-guide)
   - What is this about? Code and config for controls (e.g., middleware, env vars).
     - [Rate Limiting Configuration](#rate-limiting-configuration)
     - [Security Middleware](#security-middleware)
     - [Environment Variables](#environment-variables)
9. [Monitoring & Logging](#monitoring--logging)
   - What is this about? Tracking events and metrics.
10. [Testing Security Features](#testing-security-features)
    - What is this about? Unit/integration tests for controls.
11. [Production Deployment Considerations](#production-deployment-considerations)
    - What is this about? Scaling, multi-instance, and provider tweaks.
12. [Security Checklist](#security-checklist)
    - What is this about? Pre/post-deployment checks.

Note: For authentication provider integrations and modes, see [AUTH.md](./AUTH.md).

---

## Introduction & Design Philosophy

### What is this about?
This document provides a comprehensive security guide for our FastAPI-based application, covering not just API endpoints but the full security architecture. It ensures provider-agnostic protections that work across deployment environments.

### Our Approach
Our security model emphasizes app-layer protections with defense in depth, remaining consistent regardless of hosting. We prioritize simplicity, performance, and clear separation of public vs internal concerns.

For authentication architecture details (JWT basics, provider modes, and the Neon-first plan), see [AUTH.md](./AUTH.md).

### Core Principles

1. **Provider Independence**: Security features work identically on AWS, Azure, GCP, Render, DigitalOcean, Fly.io, Railway, or self-hosted environments
2. **Defense in Depth**: Multiple layers of protection at the application level
3. **Zero Configuration**: Secure by default with sensible defaults
4. **Performance First**: Minimal overhead from security middleware
5. **Clear Separation**: Distinct security policies for public vs internal endpoints

### Architecture Layers

We conceptually separate security into layers, implementing app-level within FastAPI:

- **Edge Layer** (Conceptual): Hosting providers handle TLS, DDoS, geographical distribution
- **App Layer** (Our Focus): We control rate limiting, authentication, abuse detection, request validation

### Default Networking Policy (SSR/BFF-first)

The default deployment keeps the backend API private and reachable only from the frontend SSR/BFF service over the provider’s internal network.

- Flow: **Browser → Frontend SSR (BFF) → Backend API**
- Backend Public Networking: **disabled** in production; use provider private networking (e.g., `http://<backend>.railway.internal:8000`).
- Server-only configuration: The SSR service reads an internal URL (e.g., `INTERNAL_API_URL`) and performs server-to-server calls.
- No client-exposed API host: Do not ship API hosts to the browser via `VITE_*` variables. If SPA mode is temporarily required, expose the API publicly with strict CORS and explicitly set a public `VITE_API_URL`. SSR/BFF remains the default and recommended policy.

---

## Defense in Depth Hierarchy

### What is this about?
Defense in depth means multiple overlapping security layers, so if one fails, others protect the system. We organize protections hierarchically, starting from the outermost (edge) to innermost (app code).

### Our Approach
We remain provider-agnostic but recommend leveraging provider features where available. At the top is a Web Application Firewall (WAF), which we don't enable by default for cost/simplicity, so we strengthen lower layers. Hierarchy:

1. **Web Application Firewall (WAF)**: Advanced threat detection at the edge (e.g., SQL injection, XSS patterns). Not default due to costs (Cloudflare Pro: ~€20/month; AWS WAF/Azure Front Door/GCP Cloud Armor: up to €300/month). Use for high-risk apps; we compensate with stronger app-level checks.
2. **Edge Protections**: Provider DDoS mitigation, TLS, basic rate limiting (e.g., Railway's Cloudflare proxy).
3. **App-Level Middleware**: Rate limiting, abuse detection, IP blocking in FastAPI.
4. **Authentication & Authorization**: JWT validation, role checks per endpoint.
5. **Input Validation**: Pydantic models, schema enforcement.

This ensures robust security without over-reliance on any layer.

---

## Hosting Provider Analysis

### What is this about?
Different providers offer varying built-in security; we analyze to guide recommendations while staying agnostic.

### Our Approach
We don't depend on provider features but recommend them as the first defense layer. For WAF, add-ons may be needed; we list costs and note where they're absent (e.g., Railway).

| Provider | Built-in Edge Services | WAF Available? | Traefik Needed? |
|----------|----------------------|---------------|-----------------|
| **Azure** | Front Door (global CDN + WAF), Application Gateway | Yes (built-in) | ❌ No - Would conflict |
| **AWS** | ALB/NLB, CloudFront, WAF | Yes (~€300/month advanced) | ❌ No - Redundant |
| **GCP** | Cloud Load Balancing, Cloud Armor | Yes (~€300/month) | ❌ No - Redundant |
| **Render** | Automatic load balancer & reverse proxy | Basic; add Cloudflare | ❌ No - Already provided |
| **DigitalOcean** | App Platform manages ingress | Basic; add Cloudflare | ❌ No - Managed for you |
| **Fly.io** | Edge routing with Fly-Replay | Basic DDoS; add Cloudflare | ❌ No - Built-in |
| **Railway** | Cloudflare proxy (DDoS, basic security) | No built-in WAF; add Cloudflare Pro (~€20/month) | ❌ No - Redundant for basics |

For smaller projects, skip WAF and rely on app-layer; for larger, budget for it.

### Why We Don't Use Traefik by Default

### What is this about?
Traefik is a reverse proxy for routing and security; we explain why it's optional.

### Our Approach
We avoid it to prevent conflicts/overhead, but include as optional for self-hosted or complex needs.

After analyzing major hosting providers, we've made the deliberate decision to **not include Traefik** as a default component. Here's why:

### Hosting Provider Analysis

| Provider | Built-in Edge Services | Traefik Needed? |
|----------|----------------------|-----------------|
| **Azure** | Front Door (global CDN + WAF), Application Gateway | ❌ No - Would conflict |
| **AWS** | ALB/NLB, CloudFront, WAF | ❌ No - Redundant |
| **GCP** | Cloud Load Balancing, Cloud Armor | ❌ No - Redundant |
| **Render** | Automatic load balancer & reverse proxy | ❌ No - Already provided |
| **DigitalOcean** | App Platform manages ingress | ❌ No - Managed for you |
| **Fly.io** | Edge routing with Fly-Replay | ❌ No - Built-in |

### Problems with Including Traefik

1. **Double Proxy Issues**: Running Traefik behind provider proxies creates unnecessary complexity and potential header/routing conflicts
2. **Resource Overhead**: Additional container consuming memory/CPU without added value
3. **Configuration Conflicts**: Provider-specific headers and routing rules may conflict with Traefik
4. **Deployment Complexity**: Extra service to manage, monitor, and scale

### When Traefik Makes Sense

Traefik remains valuable for specific scenarios (see [Optional: Advanced Traefik Setup](#optional-advanced-traefik-setup)):
- Self-hosted deployments without provider edge services
- Complex service mesh with multiple microservices
- Advanced routing requirements beyond provider capabilities
- Blue-green deployments or canary releases

### Optional: Advanced Traefik Setup

### What is this about?
Configuring Traefik for cases where provider edge isn't sufficient.

### Our Approach
Use only when needed; focus on security middlewares.

> **Note**: This section is for advanced users who have specific requirements that their hosting provider's edge services cannot fulfill.

### When to Consider Traefik

1. **Self-Hosted Infrastructure**: No provider edge services available
2. **Service Mesh**: Complex microservices requiring advanced routing
3. **Custom Middleware**: Requirements beyond standard reverse proxy features
4. **Development Environment**: Local development with production-like routing

### Basic Traefik Configuration

```yaml
# docker-compose.yml (for development/self-hosted)
version: '3.8'

services:
  traefik:
    image: traefik:v2.10
    command:
      - "--api.insecure=true"
      - "--providers.docker=true"
      - "--entrypoints.web.address=:80"
      - "--entrypoints.websecure.address=:443"
    ports:
      - "80:80"
      - "443:443"
      - "8080:8080"  # Traefik dashboard
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - ./traefik/certs:/certs:ro
    networks:
      - web

  fastapi:
    build: .
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.api.rule=Host(`api.yourdomain.com`)"
      - "traefik.http.routers.api.entrypoints=websecure"
      - "traefik.http.routers.api.tls=true"
      # Rate limiting at edge
      - "traefik.http.middlewares.api-ratelimit.ratelimit.average=100"
      - "traefik.http.middlewares.api-ratelimit.ratelimit.burst=50"
      - "traefik.http.routers.api.middlewares=api-ratelimit"
    networks:
      - web

networks:
  web:
    external: true
```

### Advanced Traefik Features

```yaml
# traefik/dynamic.yml
http:
  middlewares:
    # IP Whitelist for internal endpoints
    internal-whitelist:
      ipWhiteList:
        sourceRange:
          - "10.0.0.0/8"
          - "172.16.0.0/12"
          - "192.168.0.0/16"

    # Security headers
    security-headers:
      headers:
        frameDeny: true
        sslRedirect: true
        browserXssFilter: true
        contentTypeNosniff: true
        stsIncludeSubdomains: true
        stsPreload: true
        stsSeconds: 31536000

    # Custom rate limits per route
    api-strict-limit:
      rateLimit:
        average: 10
        period: 1m
        burst: 5

  routers:
    # Internal endpoints with IP whitelist
    internal-api:
      rule: "Host(`api.yourdomain.com`) && PathPrefix(`/internal`)"
      service: fastapi
      middlewares:
        - internal-whitelist
        - security-headers
      tls:
        certResolver: letsencrypt
```

For detailed Traefik configuration and more examples, refer to the [Traefik documentation](https://doc.traefik.io/traefik/).

---

## Security Architecture Overview

### What is this about?
High-level diagram of how requests flow through security layers.

### Our Approach
With dockerized SSR, the React server acts as an additional proxy, reducing direct backend exposure. Browser → React Server → FastAPI.

```
┌─────────────┐     ┌─────────────────────┐     ┌─────────────────┐
│   Client    │────▶│  Provider Edge      │────▶│  FastAPI App    │
└─────────────┘     │  (TLS, DDoS, CDN)   │     │  (Our Security) │
                    └─────────────────────┘     └─────────────────┘
                                                        │
                    ┌────────────────────────────────────┴─────────────┐
                    │                                                  │
                    ▼                                                  ▼
            ┌───────────────┐                              ┌──────────────────┐
            │ Public Routes │                              │ Internal Routes  │
            ├───────────────┤                              ├──────────────────┤
            │ • Rate Limits │                              │ • Network Only   │
            │ • CORS        │                              │ • Auth Required  │
            │ • Abuse Check │                              │ • Admin Access   │
            └───────────────┘                              └──────────────────┘
```

---

## App-Layer Security Controls

### What is this about?
This section lists concrete security controls to implement in the app, ordered by priority, with brief explanations so non-developers can follow what each does.

### High Priority Controls

#### JWT Authentication (High)

What is this about? Standard login using short-lived access tokens (JWT) sent in the Authorization header to prove a user is authenticated.

- Follow FastAPI’s official tutorial (PyJWT + passlib, HS256, `OAuth2PasswordBearer`, `get_current_user`), access token TTL ~15 minutes, include `sub` claim
  - Reference: FastAPI OAuth2 with JWT: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- Bearer tokens only (Authorization header), no CSRF for these endpoints
- Keep code minimal and aligned with the tutorial; avoid asymmetric keys in this template to reduce complexity

See provider integrations and auth modes (Neon passthrough first, optional token exchange later) in [AUTH.md](./AUTH.md).

##### OAuth2 with JWT Authentication

###### What is this about?
Secure user login using standards-based auth with tokens.

###### Our Approach
We implement OAuth2 with password hashing and JWT tokens. Alternatives: Supabase/Neon for managed OAuth2/JWT.

###### About JWT

JWT means "JSON Web Tokens".

It's a standard to codify a JSON object in a long dense string without spaces. It looks like this:

`eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adAssw5c`

It is not encrypted, so, anyone could recover the information from the contents.

But it's signed. So, when you receive a token that you emitted, you can verify that you actually emitted it.

That way, you can create a token with an expiration of, let's say, 1 week. And then when the user comes back the next day with the token, you know that user is still logged in to your system.

After a week, the token will be expired and the user will not be authorized and will have to sign in again to get a new token. And if the user (or a third party) t...

###### Install PyJWT

PyJWT is a Python library that allows you to encode and decode JWT tokens.

Install it with:

```bash
pip install pyjwt
```

###### Password hashing

Password hashing is a way to securely store passwords.

It is a one-way function, meaning that once a password is hashed, it cannot be reversed.

When a user signs up or logs in, we hash the password and store/compare the hash.

###### Why use password hashing

If your database is stolen, the attacker will not have the plaintext passwords, only the hashes, which are useless by themselves.

###### Install passlib

Passlib is a Python library that provides password hashing utilities.

Install it with:

```bash
pip install passlib[bcrypt]
```

###### Hash and verify the passwords

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)
```

###### Handle JWT tokens

```python
import jwt
from jwt.exceptions import InvalidTokenError

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
```

// Full code example as in tutorial (paste the complete example from the function response)

from datetime import datetime, timedelta, timezone
from typing import Union

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext
from pydantic import BaseModel

# to get a string like this run:
# openssl rand -hex 32
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


fake_users_db = {
    "johndoe": {
        "username": "johndoe",
        "full_name": "John Doe",
        "email": "johndoe@example.com",
        "hashed_password": "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW",
        "disabled": False,
    }
}


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Union[str, None] = None


class User(BaseModel):
    username: str
    email: Union[str, None] = None
    full_name: Union[str, None] = None
    disabled: Union[bool, None] = None


class UserInDB(User):
    hashed_password: str


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI()


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    return pwd_context.hash(password)


def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)


def authenticate_user(fake_db, username: str, password: str):
    user = get_user(fake_db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def create_access_token(data: dict, expires_delta: Union[timedelta, None] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception
    user = get_user(fake_users_db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(current_user: User = Depends(get_current_user)):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


@app.post("/token")
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> Token:
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")


@app.get("/users/me/", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user


@app.get("/users/me/items/")
async def read_own_items(current_user: User = Depends(get_current_active_user)):
    return [{"item_id": "Foo", "owner": current_user.username}]

###### Technical details about the JWT "subject" sub

The JWT specification says that there's a key `sub`, with the subject of the token.

It's optional to use it, but that's where you would put the user's identification, so we are using it here.

JWT might be used for other things apart from identifying a user and allowing them to perform operations directly on your API.

For example, you could identify a "car" or a "blog post".

Then you could add permissions about that entity, like "drive" (for the car) or "edit" (for the blog).

And then, you could give that JWT token to a user (or bot), and they could use it to perform those actions (drive the car, or edit the blog post) without even needing to have an account, just with the JWT token your API generated for that.

Using these ideas, JWT can be used for way more sophisticated scenarios.

In those cases, several of those entities could have the same ID, let's say `foo` (a user `foo`, a car `foo`, and a blog post `foo`).

So, to avoid ID collisions, when creating the JWT token for the user, you could prefix the value of the `sub` key, e.g. with `username:`. So, in this example, the value of `sub` could have been: `username:johndoe`.

The important thing to keep in mind is that the `sub` key should have a unique identifier across the entire application, and it should be a string.

###### Advanced usage with scopes

OAuth2 has the notion of "scopes".

You can use them to add a specific set of permissions to a JWT token.

Then you can give this token to a user directly or a third party, to interact with your API with a set of restrictions.

You can learn how to use them and how they are integrated into **FastAPI** later in the **Advanced User Guide**.

###### Recap

With what you have seen up to now, you can set up a secure **FastAPI** application using standards like OAuth2 and JWT.

In almost any framework handling the security becomes a rather complex subject quite quickly.

Many packages that simplify it a lot have to make many compromises with the data model, database, and available features. And some of these packages that simplify things too much actually have security flaws underneath.

**FastAPI** doesn't make any compromise with any database, data model or tool.

It gives you all the flexibility to choose the ones that fit your project the best.

And you can use directly many well maintained and widely used packages like `passlib` and `PyJWT`, because **FastAPI** doesn't require any complex mechanisms to integrate external packages.

But it provides you the tools to simplify the process as much as possible without compromising flexibility, robustness, or security.

And you can use and implement secure, standard protocols, like OAuth2 in a relatively simple way.

You can learn more in the **Advanced User Guide** about how to use OAuth2 "scopes", for a more fine-grained permission system, following these same standards. OAuth2 with scopes is the mechanism used by many big authentication providers, like Facebook, Google, GitHub, Microsoft, Twitter, etc. to authorize third party applications to interact with their APIs on behalf of their users.

For Supabase/Neon: Both use OAuth2 flows issuing JWTs; integrate via their SDKs for seamless auth.

// Note: With JWT in headers (not cookies), CSRF is not required.

#### CORS Policy (High)

What is this about? Rules that control which websites can call your API from a browser.

- Strict allow-list for SSR frontend origin(s) only; no `*` wildcard
- Allow only required methods/headers; disable credentials when using header-based JWT
- Document env-based origin configuration for dev/prod

#### Security Headers (High)

What is this about? Extra HTTP headers that harden browsers against common attack classes.

- Always set: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`
- HSTS at edge/ingress: `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`
- Content Security Policy (CSP) in production (nonce-based) to restrict which scripts/styles can run
  - Recommended CSP template (replace backend domain and generate a per-request nonce):

```
Content-Security-Policy:
  default-src 'self';
  script-src 'self' 'nonce-RAND' 'strict-dynamic';
  style-src 'self' 'nonce-RAND';
  img-src 'self' data: blob:;
  connect-src 'self' https://api.your-backend.tld;
  font-src 'self';
  base-uri 'self';
  frame-ancestors 'none';
  object-src 'none';
  require-trusted-types-for 'script';
  trusted-types dompurify default;
```

#### Error Model & Trace ID (High)

What is this about? A consistent error shape and a request ID to trace issues end-to-end.

- Standard error schema with `message`, `statusCode`, optional `code`, `details`
- Include and propagate `X-Request-ID` in all responses; log it across services
- Frontend reads `X-Request-ID` and includes it in client logs

#### XSS & CSP (High)

What is this about? Preventing malicious scripts from running in the browser and stealing data.

- Frontend: sanitize any injected HTML with DOMPurify; never store access tokens in localStorage; keep tokens in memory
- Production CSP (nonce-based) as above; add link hygiene (use `rel="noopener noreferrer"` when `target="_blank"`)
- Optional Trusted Types to force dangerous sinks through a sanitizer (`require-trusted-types-for 'script'`)

### Medium Priority Controls

#### OAuth2 Scopes & Authorization (Medium)

What is this about? Restricting what authenticated users can do (roles/scopes) and preventing data access bugs.

- Define scopes/roles centrally; enforce checks at endpoints/service layer
- Add IDOR prevention tests (ensure users can’t access others’ data by changing IDs)

#### Fetch Metadata Protections (Medium)

What is this about? Browser-provided headers that indicate the navigation context (helps block cross-site request abuse).

- Validate `Sec-Fetch-Site`, `Sec-Fetch-Mode`, `Sec-Fetch-Dest`; reject suspicious cross-site requests to sensitive endpoints

#### File Upload Security (Medium)

What is this about? Ensuring uploaded files don’t carry threats or overload the server.

- Enforce size limits, MIME/type checks, magic-byte sniffing; strip EXIF from images
- Consider antivirus/scanning pipeline for untrusted uploads; store outside of web root

#### Webhook Security (Medium)

What is this about? Verifying inbound calls from external services are genuine.

- HMAC signatures with shared secret; timestamp tolerance and replay protection
- Maintain allow-lists for webhook source IPs/domains where possible

#### Secrets & Logging Redaction (Medium)

What is this about? Avoiding accidental leakage of credentials in logs or configs.

- Never log secrets/tokens; mask sensitive fields; centralize secret management and rotation policy

#### Dependency & Container Scanning (Medium)

What is this about? Detecting known vulnerabilities in code, dependencies, and container images.

- Enable Dependabot; add `osv-scanner`/Semgrep in CI; scan container images; keep a minimal base image

### Low Priority Controls

#### WebSockets Security (Low)

What is this about? Securing real-time connections that stay open.

- Authenticate at handshake; periodically re-check token TTL; limit message size/rate

#### MFA & Password Reset (Low)

What is this about? Stronger login and safe account recovery.

- Define stance now (e.g., optional TOTP/SMS/email MFA); password reset: single-use tokens with short TTL

#### SBOM & Provenance (Low)

What is this about? A bill of materials for dependencies and signed build provenance.

- Generate SBOM (CycloneDX) in CI; consider provenance/signing for releases when maturity warrants

---

## Public Endpoints Security

### What is this about?
Protections for internet-accessible APIs, assuming attacks will occur.

### Our Approach
With SSR proxying, public endpoints are called internally by the React server, but we still apply full protections as if exposed. Focus on limiting damage.

### App Layer Rate Limiting

### What is this about?
Restricting request frequency to prevent abuse.

We use **SlowAPI** (FastAPI-compatible version of Flask-Limiter) for granular rate limiting:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Initialize limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"  # Use Redis in production for multi-instance
)

# Add to FastAPI app
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Apply to specific endpoints
@app.post("/api/v1/chat")
@limiter.limit("15/minute")
async def chat_endpoint(request: Request, message: ChatMessage):
    """Public chat endpoint with rate limiting"""
    return {"response": "Your message was received"}
```

### Rate Limit Strategy

| Endpoint Type | Rate Limit | Reasoning |
|--------------|------------|-----------|
| **Chat/AI** | 15/minute | Prevents abuse while allowing conversation flow |
| **File Download** | 10/minute | Controls bandwidth usage |
| **Search** | 30/minute | Allows reasonable search behavior |
| **Health Checks** | 60/minute | Supports monitoring tools |
| **Authentication** | 5/minute | Prevents brute force attacks |

#### SlowAPI vs FastAPI Limiter Comparison
We currently use SlowAPI but are evaluating FastAPI Limiter.

- **SlowAPI**: Adapted from Flask-Limiter; supports memory/Redis storage, granular limits (e.g., per endpoint/IP). Mature, but not native to FastAPI.
- **FastAPI Limiter**: Native FastAPI integration; similar features (Redis/memory), potentially better performance/async support. Lighter, but fewer advanced options like cost-based limiting.

We lean toward FastAPI Limiter for better ecosystem fit; test both in production loads.

### Abuse Detection Patterns

```python
# core/rate_limit.py
from slowapi import Limiter
from slowapi.util import get_remote_address
from core.config import settings

def create_limiter():
    """Create and configure rate limiter"""
    storage_uri = "memory://"  # Default in-memory storage

    if settings.REDIS_URL and settings.RATE_LIMIT_USE_REDIS:
        storage_uri = settings.REDIS_URL  # Use Redis for distributed limiting

    return Limiter(
        key_func=get_remote_address,
        storage_uri=storage_uri,
        enabled=settings.RATE_LIMIT_ENABLED  # Can disable for testing
    )

# Rate limit decorators for common use cases
rate_limit_auth = "5/minute"
rate_limit_api_heavy = "10/minute"
rate_limit_api_normal = "60/minute"
rate_limit_api_light = "120/minute"
```

### IP Blocking System

```python
# core/rate_limit.py
from slowapi import Limiter
from slowapi.util import get_remote_address
from core.config import settings

def create_limiter():
    """Create and configure rate limiter"""
    storage_uri = "memory://"  # Default in-memory storage

    if settings.REDIS_URL and settings.RATE_LIMIT_USE_REDIS:
        storage_uri = settings.REDIS_URL  # Use Redis for distributed limiting

    return Limiter(
        key_func=get_remote_address,
        storage_uri=storage_uri,
        enabled=settings.RATE_LIMIT_ENABLED  # Can disable for testing
    )

# Rate limit decorators for common use cases
rate_limit_auth = "5/minute"
rate_limit_api_heavy = "10/minute"
rate_limit_api_normal = "60/minute"
rate_limit_api_light = "120/minute"
```

---

## Internal Endpoints Security

### What is this about?
Protections for admin/sensitive operations, not intended for public access.

### Our Approach
With Starlette Admin in backend and SSR proxying, internals remain isolated. Use network checks + auth; expose only via secure tunnels if needed.

### Network Isolation

The most secure approach is to **not expose internal endpoints to the public internet at all**:

```python
# main.py
from fastapi import FastAPI, Request, HTTPException
import ipaddress

# Separate routers for clear organization
public_router = APIRouter(prefix="/api/v1")
internal_router = APIRouter(prefix="/internal")

# Network-based access control
INTERNAL_NETWORKS = [
    ipaddress.ip_network("10.0.0.0/8"),      # Private network
    ipaddress.ip_network("172.16.0.0/12"),   # Private network
    ipaddress.ip_network("192.168.0.0/16"),  # Private network
    ipaddress.ip_network("127.0.0.1/32"),    # Localhost
]

async def verify_internal_access(request: Request):
    """Dependency to verify internal network access"""
    client_ip = ipaddress.ip_address(request.client.host)

    if not any(client_ip in network for network in INTERNAL_NETWORKS):
        raise HTTPException(403, "Access denied - internal network only")
```

### Authentication Guards (High – private networking)

For service-to-service calls over private networking (e.g., SSR → API), add a lightweight internal API key guard. This provides explicit control beyond network trust and prevents other internal services from calling the API without a shared secret. Treat this as high priority in SSR/BFF deployments.

```python
# app/auth/__init__.py
from fastapi import Depends, Header, HTTPException
from app.core.config import get_settings

async def require_internal_api_key(x_internal_key: str | None = Header(None, convert_underscores=False)) -> None:
    settings = get_settings()
    if not settings.internal_api_key:
        return None  # guard disabled when unset
    if not x_internal_key or x_internal_key != settings.internal_api_key:
        raise HTTPException(403, "Invalid or missing internal API key")
    return None

# Usage at router level (applies to all v1 endpoints)
from fastapi import APIRouter, Depends
from app.auth import require_internal_api_key

api_router = APIRouter(prefix="/api/v1", dependencies=[Depends(require_internal_api_key)])
api_router.include_router(health_router)
```

Frontend SSR should send the header only from the server runtime:

```ts
// frontend/server.ts
const INTERNAL_API_KEY = process.env.INTERNAL_API_KEY || ''
const headers: Record<string, string> = { Accept: 'application/json' }
if (INTERNAL_API_KEY) headers['X-Internal-Key'] = INTERNAL_API_KEY
await fetch(internalApiUrl, { headers })
```

Testing: include tests asserting 403 on missing/wrong key and 200 on correct key for a representative endpoint, e.g., `/api/v1/health`.

---

## Implementation Guide

### What is this about?
Practical code for implementing security features.

### Our Approach
Focus on modular, configurable components. Use environment vars for toggles.

### Rate Limiting Configuration

```python
# core/rate_limit.py
from slowapi import Limiter
from slowapi.util import get_remote_address
from core.config import settings

def create_limiter():
    """Create and configure rate limiter"""
    storage_uri = "memory://"  # Default in-memory storage

    if settings.REDIS_URL and settings.RATE_LIMIT_USE_REDIS:
        storage_uri = settings.REDIS_URL  # Use Redis for distributed limiting

    return Limiter(
        key_func=get_remote_address,
        storage_uri=storage_uri,
        enabled=settings.RATE_LIMIT_ENABLED  # Can disable for testing
    )

# Rate limit decorators for common use cases
rate_limit_auth = "5/minute"
rate_limit_api_heavy = "10/minute"
rate_limit_api_normal = "60/minute"
rate_limit_api_light = "120/minute"
```

### Security Middleware

```python
# middleware/security.py
import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses"""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)

        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Remove server header
        response.headers.pop("Server", None)

        # Add request ID for tracking
        request_id = request.state.request_id if hasattr(request.state, "request_id") else "unknown"
        response.headers["X-Request-ID"] = request_id

        # Log request
        process_time = time.time() - start_time
        logger.info(
            f"{request.method} {request.url.path} - {response.status_code} - {process_time:.3f}s",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "process_time": process_time,
                "client_ip": request.client.host
            }
        )

        return response
```

### Environment Variables

```bash
# .env.example

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_USE_REDIS=false  # Set to true for production with multiple instances
REDIS_URL=redis://localhost:6379/0

# Security
INTERNAL_API_KEY=your-strong-api-key-here
ALLOWED_ORIGINS=http://localhost:3000,https://yourdomain.com
MAX_REQUEST_SIZE=10485760  # 10MB in bytes

# IP Blocking
IP_BLOCK_THRESHOLD=5  # Suspicious activities before blocking
IP_BLOCK_DURATION_MINUTES=60

# Monitoring
ENABLE_SECURITY_LOGGING=true
LOG_SUSPICIOUS_ACTIVITY=true
```

---

## Monitoring & Logging

### What is this about?
Tracking security events and metrics for detection and response.

### Our Approach
Use structured logging and in-memory metrics; scale to external systems in production.

### Structured Logging

```python
# utils/logging.py
import logging
import json
from datetime import datetime

class SecurityLogger:
    """Structured logging for security events"""

    def __init__(self, name: str):
        self.logger = logging.getLogger(name)

    def log_security_event(self, event_type: str, details: dict):
        """Log security event with structured data"""
        event = {
            "timestamp": datetime.utcnow().isoformat(),
            "type": event_type,
            "details": details
        }

        if event_type in ["blocked_ip", "sql_injection", "rate_limit_exceeded"]:
            self.logger.warning(json.dumps(event))
        else:
            self.logger.info(json.dumps(event))

    def log_rate_limit(self, ip: str, endpoint: str, limit: str):
        self.log_security_event("rate_limit_exceeded", {
            "client_ip": ip,
            "endpoint": endpoint,
            "limit": limit
        })

    def log_suspicious_activity(self, ip: str, activity_type: str, details: dict = None):
        self.log_security_event("suspicious_activity", {
            "client_ip": ip,
            "activity_type": activity_type,
            "details": details or {}
        })
```

### Metrics Collection

```python
# services/metrics.py
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
import asyncio

@dataclass
class SecurityMetrics:
    """Collect security-related metrics"""
    requests_total: int = 0
    requests_blocked: int = 0
    rate_limits_hit: int = 0
    suspicious_activities: dict = field(default_factory=lambda: defaultdict(int))
    blocked_ips: set = field(default_factory=set)

    def record_request(self):
        self.requests_total += 1

    def record_blocked_request(self, reason: str):
        self.requests_blocked += 1
        self.suspicious_activities[reason] += 1

    def record_rate_limit(self):
        self.rate_limits_hit += 1

    def get_summary(self) -> dict:
        """Get metrics summary"""
        return {
            "requests_total": self.requests_total,
            "requests_blocked": self.requests_blocked,
            "rate_limits_hit": self.rate_limits_hit,
            "suspicious_activities": dict(self.suspicious_activities),
            "blocked_ips_count": len(self.blocked_ips)
        }

# Global metrics instance
security_metrics = SecurityMetrics()
```

---

## Testing Security Features

### What is this about?
Validating security implementations work as expected.

### Our Approach
Combine unit tests for isolated features and integration tests for end-to-end flows.

### Unit Tests

```python
# tests/test_security.py
import pytest
from fastapi.testclient import TestClient
from main import app

class TestRateLimiting:
    """Test rate limiting functionality"""

    def test_rate_limit_enforcement(self, client: TestClient):
        """Test that rate limits are enforced"""
        endpoint = "/api/v1/chat"

        # Make requests up to limit
        for i in range(15):
            response = client.post(endpoint, json={"message": "test"})
            assert response.status_code == 200

        # 16th request should be rate limited
        response = client.post(endpoint, json={"message": "test"})
        assert response.status_code == 429
        assert "rate limit exceeded" in response.json()["detail"].lower()

    def test_rate_limit_reset(self, client: TestClient):
        """Test that rate limits reset after time window"""
        # Implementation depends on your testing strategy
        pass

class TestAbuseDetection:
    """Test abuse detection patterns"""

    def test_sql_injection_detection(self, client: TestClient):
        """Test SQL injection pattern detection"""
        response = client.get("/api/v1/search?q='; DROP TABLE users;--")
        assert response.status_code == 400

    def test_suspicious_user_agent(self, client: TestClient):
        """Test suspicious user agent blocking"""
        headers = {"User-Agent": "sqlmap/1.0"}
        response = client.get("/api/v1/health", headers=headers)
        assert response.status_code == 403

    def test_oversized_request(self, client: TestClient):
        """Test oversized request rejection"""
        large_data = "x" * (11 * 1024 * 1024)  # 11MB
        response = client.post("/api/v1/upload", data=large_data)
        assert response.status_code == 413
```

### Integration Tests

```bash
#!/bin/bash
# tests/integration/test_security.sh

echo "Testing Rate Limiting..."
for i in {1..20}; do
    response=$(curl -s -o /dev/null -w "%{http_code}" -X POST \
        http://localhost:8000/api/v1/chat \
        -H "Content-Type: application/json" \
        -d '{"message": "test"}')
    echo "Request $i: HTTP $response"

    if [ $i -gt 15 ] && [ "$response" != "429" ]; then
        echo "ERROR: Expected rate limiting at request $i"
        exit 1
    fi
done

echo -e "\nTesting SQL Injection Detection..."
response=$(curl -s -o /dev/null -w "%{http_code}" \
    "http://localhost:8000/api/v1/search?q=1'%20OR%20'1'='1")
if [ "$response" != "400" ]; then
    echo "ERROR: SQL injection not detected"
    exit 1
fi

echo -e "\nTesting Suspicious User Agent..."
response=$(curl -s -o /dev/null -w "%{http_code}" \
    -H "User-Agent: sqlmap/1.0" \
    http://localhost:8000/api/v1/health)
if [ "$response" != "403" ]; then
    echo "ERROR: Suspicious user agent not blocked"
    exit 1
fi

echo -e "\nAll security tests passed!"
```

---

## Production Deployment Considerations

### What is this about?
Guidance for scaling and provider-specific tweaks.

### Our Approach
Focus on multi-instance reliability and leveraging provider strengths.

### Multi-Instance Deployments

When running multiple FastAPI instances:

1. **Use Redis for Rate Limiting**:
   ```python
   # Use Redis for distributed rate limiting
   RATE_LIMIT_USE_REDIS=true
   REDIS_URL=redis://your-redis-instance:6379/0
   ```

2. **Shared Session Storage**: Store IP blocking data in Redis/database instead of memory

3. **Load Balancer Configuration**: Ensure your provider's load balancer preserves client IPs:
   ```python
   # For providers that use X-Forwarded-For
   from slowapi.util import get_ipaddr

   limiter = Limiter(
       key_func=get_ipaddr,  # Handles X-Forwarded-For
       ...
   )
   ```

### Provider-Specific Considerations

#### AWS
- Use AWS WAF for additional protection
- Configure ALB to preserve client IPs
- Consider API Gateway for advanced rate limiting

#### Azure
- Leverage Azure Front Door's built-in DDoS protection
- Use Application Insights for monitoring
- Configure Application Gateway rules

#### Google Cloud
- Use Cloud Armor for WAF capabilities
- Configure Cloud Load Balancing properly
- Integrate with Cloud Monitoring

#### Render/DigitalOcean/Fly.io
- Trust their built-in protections
- Focus on app-layer security
- Monitor using their dashboards

With dockerized React SSR, backend endpoints are proxied internally; still apply all app-level security as the proxy is part of the trusted stack.

---

## Security Checklist

### What is this about?
Pre- and post-deployment checks to ensure security is implemented correctly.

### Our Approach
Use as a guide before launches and during audits.

### Pre-Deployment Checklist

- [ ] **Environment Variables**
  - [ ] Strong `INTERNAL_API_KEY` set
  - [ ] `ALLOWED_ORIGINS` configured for CORS
  - [ ] Rate limiting enabled and configured
  - [ ] Redis URL set for production (if using multiple instances)

- [ ] **Public Endpoints**
  - [ ] All public endpoints have appropriate rate limits
  - [ ] Input validation implemented
  - [ ] SQL injection patterns blocked
  - [ ] Request size limits enforced

- [ ] **Internal Endpoints**
  - [ ] Network isolation configured OR
  - [ ] Strong authentication required
  - [ ] Not exposed to public internet unnecessarily

- [ ] **Monitoring**
  - [ ] Security logging enabled
  - [ ] Metrics collection active
  - [ ] Alerts configured for suspicious activities

- [ ] **Testing**
  - [ ] Rate limiting tests pass
  - [ ] Abuse detection tests pass
  - [ ] Security headers present
  - [ ] Internal endpoints properly protected

### Post-Deployment Monitoring

- [ ] Monitor rate limit hits - adjust if too restrictive
- [ ] Review blocked IPs - check for false positives
- [ ] Analyze suspicious activity patterns
- [ ] Update security patterns based on actual attacks
- [ ] Regular security audits

---

## Conclusion

This security architecture provides robust protection for FastAPI applications without requiring external reverse proxies. By focusing on app-layer security, we ensure consistent protection across all hosting providers while maintaining simplicity and performance.

Remember: Security is an ongoing process. Regularly review logs, update patterns, and adapt to new threats as they emerge.
