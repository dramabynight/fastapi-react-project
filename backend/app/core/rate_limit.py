"""Optional rate limiting integration using SlowAPI.

This module exposes a `limiter` object that can be used as a decorator
on FastAPI endpoints. When rate limiting is disabled via settings,
the decorator is a no-op and does not affect behavior.

Design goals:
- Provider-agnostic, local-only defaults
- Controlled via environment variables (pydantic-settings)
- Minimal coupling: endpoints import only `limiter`
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any, Callable

from app.core.config import get_settings


class _NoopLimiter:
    """Fallback limiter that performs no limiting.

    Provides a `.limit()` method compatible with SlowAPI's API but
    returns the function unchanged.
    """

    def limit(
        self, *_args: Any, **_kwargs: Any
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:  # noqa: D401
            return func

        return decorator


@lru_cache()
def _build_limiter() -> Any:
    # Import lazily
    from slowapi import Limiter
    from slowapi.util import get_remote_address

    # Always return a real Limiter instance (with no global defaults).
    # Enforcement only happens when middleware/handlers are registered.
    return Limiter(key_func=get_remote_address, default_limits=[])


# Public symbol used by endpoints
limiter: Any = _build_limiter()


def register_exception_handler(app: Any) -> None:
    """Register SlowAPI exception handler and middleware when enabled.

    Safe to call regardless of enablement; becomes a no-op if disabled.
    """

    settings = get_settings()
    if not settings.rate_limit_enabled:
        return

    from slowapi import _rate_limit_exceeded_handler
    from slowapi.errors import RateLimitExceeded
    from slowapi.middleware import SlowAPIMiddleware

    app.state.limiter = limiter

    def _handler(request, exc: RateLimitExceeded):  # type: ignore[override]
        """Wrap SlowAPI's default handler to ensure Retry-After header is present.

        Some transports/tests may not see the header depending on upstream
        defaults. We guarantee a conservative value (1 second) when missing.
        """
        response = _rate_limit_exceeded_handler(request, exc)
        if "Retry-After" not in response.headers:
            response.headers["Retry-After"] = "1"
        return response

    app.add_exception_handler(RateLimitExceeded, _handler)
    app.add_middleware(SlowAPIMiddleware)
