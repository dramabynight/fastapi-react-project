# Deployments (Provider-Agnostic)

This folder documents deployment options without changing the FastAPI app. The app is always deployed as a container (Dockerfile at repo root). Each provider has its own subfolder with instructions, CI workflow samples, and optional scripts.

- `railway/`: Deploy to Railway using our Dockerfile (via Railway CLI or GitHub Actions). Traefik is local-only and is not deployed to Railway.
- `docker/`: Local provider-agnostic compose (see root `compose.yaml`).
- `terraform/`: Reserved for future infra modules (registries, DNS, etc.). Railway currently has no official Terraform provider.

Common environment contract (maps to `.env.example` and `app/core/config.py`):
- `APP_NAME`, `DEBUG`, `CORS_ORIGINS`
- Optional: `DATABASE_URL`, `REDIS_URL`
- Rate limiting: `RATE_LIMIT_ENABLED`, `RATE_LIMIT_DEFAULT`

CI policy
- Keep workflows provider-specific. Prefer manual dispatch or tagged releases over auto-deploy on every push.
