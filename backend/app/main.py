"""FastAPI application setup and lifecycle."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from redis.asyncio import Redis

from app.api.v1.health import router as health_router
from app.core.config import Settings, get_settings
from app.core.database import create_database_engine


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the API application, allowing explicit settings in tests."""
    app_settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        if not app_settings.database_url:
            raise RuntimeError("DATABASE_URL must be configured before startup")

        logging.basicConfig(
            level=app_settings.log_level.upper(),
            format="%(asctime)s %(levelname)s %(name)s %(message)s",
        )
        engine = create_database_engine(app_settings.database_url)
        redis_client = Redis.from_url(
            app_settings.redis_url,
            decode_responses=True,
            socket_connect_timeout=3,
            socket_timeout=3,
        )
        application.state.database_engine = engine
        application.state.redis_client = redis_client
        try:
            yield
        finally:
            await redis_client.aclose()
            await engine.dispose()

    application = FastAPI(
        title=app_settings.app_name,
        version="0.1.0",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[app_settings.frontend_origin],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    )
    application.include_router(health_router, prefix=app_settings.api_prefix)
    return application


app = create_app()
