# Provider-agnostic Dockerfile for FastAPI app using uv for installs
#
# Build:
#   docker build -t fastapi-template:local .
# Run:
#   docker run --rm -p 8000:8000 --env-file .env fastapi-template:local

FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# Install system dependencies (minimal)
RUN apt-get update -y && \
    apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install --no-cache-dir uv

# Copy project metadata and lockfile first for better caching
COPY pyproject.toml uv.lock ./

# Install project dependencies (no dev deps)
RUN uv sync --frozen --no-dev

# Copy application code
COPY ./app ./app
COPY ./alembic ./alembic
COPY ./alembic.ini ./

EXPOSE 8000

# Optional container healthcheck hitting FastAPI health endpoint (IPv6 then IPv4)
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD curl -fsS 'http://[::1]:8000/api/v1/health' || curl -fsS 'http://127.0.0.1:8000/api/v1/health' || exit 1

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "::", "--port", "8000"]
