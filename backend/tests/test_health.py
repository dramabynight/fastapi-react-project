from __future__ import annotations

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.core.config import get_settings


@pytest.mark.asyncio
async def test_health_endpoint_returns_healthy_status() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "healthy"
    assert payload["service"] == "fastapi-template"


@pytest.mark.asyncio
async def test_liveness_endpoint_returns_alive_status() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/health/liveness")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "alive"
    assert payload["service"] == "fastapi-template"


@pytest.mark.asyncio
async def test_readiness_endpoint_returns_ready_status() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/health/readiness")
        assert response.status_code == 200
        payload = response.json()
        assert payload["status"] == "ready"
        assert payload["service"] == "fastapi-template"


@pytest.mark.asyncio
async def test_internal_api_key_required_when_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    """When INTERNAL_API_KEY is set, endpoints should require the header.

    This asserts both the failure path (missing/wrong key) and success path
    (correct key) for the /health route as a representative example.
    """
    # Configure key and clear cached settings so env is re-read
    monkeypatch.setenv("INTERNAL_API_KEY", "secret123")
    get_settings.cache_clear()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Missing header → 403
        r1 = await client.get("/api/v1/health")
        assert r1.status_code == 403
        # Wrong header → 403
        r2 = await client.get("/api/v1/health", headers={"X-Internal-Key": "nope"})
        assert r2.status_code == 403
        # Correct header → 200
        r3 = await client.get("/api/v1/health", headers={"X-Internal-Key": "secret123"})
        assert r3.status_code == 200

    # Clean up cache
    get_settings.cache_clear()
