"""Authentication helpers for internal and user-facing flows.

Currently includes a lightweight internal API key guard used for
service-to-service requests over private networking. When the key is
unset, the guard is a no-op and allows requests.
"""

from __future__ import annotations

from fastapi import Header, HTTPException

from app.core.config import get_settings


async def require_internal_api_key(x_internal_key: str | None = Header(default=None)) -> None:
    """Require a valid internal API key if configured.

    - Reads `internal_api_key` from settings (env: INTERNAL_API_KEY).
    - If configured, compares it with the `X-Internal-Key` header.
    - If missing or mismatch, responds with 403.
    - If not configured, becomes a no-op to keep local/dev friction low.
    """
    settings = get_settings()
    if not settings.internal_api_key:
        return None
    if not x_internal_key or x_internal_key != settings.internal_api_key:
        raise HTTPException(status_code=403, detail="Invalid or missing internal API key")
    return None
