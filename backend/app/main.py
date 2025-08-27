"""FastAPI application entrypoint.

Provides the ASGI `app` for local development and testing.
Includes API v1 router and lifespan-based startup/shutdown logging.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.v1.routes import api_router
from app.core.config import get_settings
from app.core.rate_limit import register_exception_handler as register_rate_limit


@asynccontextmanager
async def app_lifespan(_: FastAPI):
    """Application lifespan for startup/shutdown hooks.

    Uses FastAPI's recommended lifespan events instead of deprecated on_event.
    """
    settings = get_settings()
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    logger.info("Application starting: %s", settings.app_name)
    try:
        yield
    finally:
        logger.info("Application shutdown: %s", settings.app_name)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance.

    Returns:
        FastAPI: Configured FastAPI app.
    """
    settings = get_settings()

    app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=app_lifespan)
    app.include_router(api_router)
    # Optional: register rate limiting if enabled via settings
    register_rate_limit(app)

    return app


# ASGI application for servers and test clients
app = create_app()
