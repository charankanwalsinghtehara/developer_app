"""SQLAlchemy async engine construction."""

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine


def create_database_engine(database_url: str) -> AsyncEngine:
    """Create the process-wide async engine with connection health checks."""
    return create_async_engine(database_url, pool_pre_ping=True)
