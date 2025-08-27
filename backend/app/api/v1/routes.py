"""API v1 router aggregation.

This module collects all v1 routes under the '/api/v1' prefix.

Security Architecture:
- SSR-based frontend: Browser only talks to frontend container, API routes not exposed to browsers
- Internal communication: Frontend SSR container calls backend API over private networking
- Router-level protection: All /api/v1 endpoints require internal API key authentication
- Defense in depth: Combines network isolation + authentication for internal endpoints

This ensures that:
• API endpoints are only accessible from authenticated internal services (SSR frontend)
• No accidental exposure of backend endpoints to the public internet
• Consistent security posture across all v1 API endpoints
• Automatic protection for new routes added to this router

For detailed security implementation, see backend/docs/SECURITY.md
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.v1.health import router as health_router
from app.auth import require_internal_api_key


api_router = APIRouter(prefix="/api/v1", dependencies=[Depends(require_internal_api_key)])
api_router.include_router(health_router)
