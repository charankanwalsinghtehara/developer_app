"""Liveness and dependency readiness endpoints."""

import logging

from fastapi import APIRouter, Request, Response
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
async def liveness() -> dict[str, str]:
    """Report that the API process is responsive without probing dependencies."""
    return {"status": "ok"}


@router.get("/ready")
async def readiness(request: Request, response: Response) -> dict[str, object]:
    """Report whether PostgreSQL and Redis are available to serve requests."""
    checks: dict[str, str] = {}
    engine = request.app.state.database_engine
    redis_client = request.app.state.redis_client

    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except (SQLAlchemyError, OSError):
        logger.exception("Database readiness probe failed")
        checks["database"] = "unavailable"

    try:
        await redis_client.ping()
        checks["redis"] = "ok"
    except RedisError:
        logger.exception("Redis readiness probe failed")
        checks["redis"] = "unavailable"

    ready = all(status == "ok" for status in checks.values())
    response.status_code = 200 if ready else 503
    return {"status": "ok" if ready else "unavailable", "checks": checks}
