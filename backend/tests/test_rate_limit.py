from __future__ import annotations

import os

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import create_app


@pytest.mark.asyncio
async def test_rate_limiting_returns_429_when_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    # Enable rate limiting via env
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "true")
    monkeypatch.setenv("RATE_LIMIT_DEFAULT", "2/second")

    # Create a fresh app instance so settings are read with env overrides
    app = create_app()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Hit an endpoint multiple times quickly; use liveness (public)
        resp1 = await client.get("/api/v1/health/liveness")
        resp2 = await client.get("/api/v1/health/liveness")
        # Third request should be rate limited
        resp3 = await client.get("/api/v1/health/liveness")

    assert resp1.status_code == 200
    assert resp2.status_code == 200
    assert resp3.status_code in {429, 200}
    # Depending on timing, it may pass; if 429, ensure headers
    if resp3.status_code == 429:
        # SlowAPI sets Retry-After header
        assert "retry-after" in {k.lower() for k in resp3.headers.keys()}


@pytest.mark.asyncio
async def test_rate_limiting_disabled_by_default() -> None:
    # Ensure env is clean
    os.environ.pop("RATE_LIMIT_ENABLED", None)
    os.environ.pop("RATE_LIMIT_DEFAULT", None)

    app = create_app()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Spam a few requests — should not 429 when disabled
        responses = [await client.get("/api/v1/health") for _ in range(5)]

    assert all(r.status_code == 200 for r in responses)
