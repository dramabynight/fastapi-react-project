"""Health check endpoint for basic liveness monitoring.

Route: GET /api/v1/health
"""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Request
from app.core.rate_limit import limiter

from app.core.config import get_settings


router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health_check() -> dict[str, str]:
    """Return a basic health status payload.

    Returns:
        dict[str, str]: Health status, service name, and current timestamp.
    """
    settings = get_settings()
    return {
        "status": "healthy",
        "service": settings.app_name,
        "timestamp": datetime.now(tz=timezone.utc).isoformat(),
    }


@router.get("/liveness")
@limiter.limit(lambda: get_settings().rate_limit_default)
async def liveness(request: Request) -> dict[str, str]:
    """Kubernetes-style liveness probe.

    Returns 200 when the process is up.
    """
    settings = get_settings()
    return {
        "status": "alive",
        "service": settings.app_name,
        "timestamp": datetime.now(tz=timezone.utc).isoformat(),
    }


@router.get("/readiness")
@limiter.limit(lambda: get_settings().rate_limit_default)
async def readiness(request: Request) -> dict[str, str]:
    """Kubernetes-style readiness probe.

    Returns 200 when the service is ready to accept traffic.
    Currently identical to liveness; later extend with dependency checks.
    """
    settings = get_settings()
    return {
        "status": "ready",
        "service": settings.app_name,
        "timestamp": datetime.now(tz=timezone.utc).isoformat(),
    }
