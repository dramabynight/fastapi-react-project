# Docker Testing Guide (Provider‑agnostic)

## Overview

This guide shows how to build and test the container locally. It is provider‑agnostic and matches this repository layout (root‑level `Dockerfile`).

## Prerequisites

1. Install Docker Desktop (macOS/Windows) or Docker Engine (Linux)
2. Start Docker
3. Verify:
   - `docker --version`
   - `docker info`

## Quick start

### Build the image
```bash
docker build -t fastapi-template:local .
```

### Run the container
```bash
docker run --rm -p 8000:8000 --env-file .env fastapi-template:local
```

Open http://127.0.0.1:8000/api/v1/health and expect a JSON payload with `{"status": "healthy"}`.

## Automated Docker tests (pytest)

We include optional pytest‑based Docker smoke tests. They are skipped by default and can be enabled via an environment variable.

Run only Docker tests:
```bash
RUN_DOCKER_TESTS=1 uv run pytest -q tests/docker
```

Or run the whole test suite with Docker tests enabled:
```bash
RUN_DOCKER_TESTS=1 uv run pytest -q
```

What the tests do:
- Check Docker availability and daemon status
- Build the image from the root `Dockerfile`
- Start a container on a free host port
- Poll `/api/v1/health` until healthy or timeout
- Clean up container and image

## Troubleshooting

### Docker not running
```bash
Cannot connect to the Docker daemon
```
Start Docker Desktop (macOS/Windows) or the Docker daemon (Linux).

### Port already in use
The tests pick a free ephemeral host port automatically. For manual runs, map to a different port, for example `-p 8001:8000`.

### Build failures
Inspect the build logs. Common remedies:
- Ensure internet connectivity (base image pulls)
- Clear local cache: `docker builder prune`

## Maintenance tips

- Rebuild when `pyproject.toml` or `uv.lock` changes (dependency layers)
- Keep image size reasonable; prefer slim base images
- Use multi‑stage builds if you add compile‑time tooling later

## Handy commands

```bash
# Check Docker availability
docker --version && docker info

# Build and tag
docker build -t fastapi-template:local .

# Run locally
docker run --rm -p 8000:8000 --env-file .env fastapi-template:local

# Remove dangling images
docker image prune -f

# Remove local test tag
docker rmi fastapi-template:local || true
```
