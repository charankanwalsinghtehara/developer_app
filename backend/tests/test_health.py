"""Health endpoint contract tests."""

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_liveness_is_independent_of_external_services() -> None:
    app = create_app(Settings(database_url="postgresql+asyncpg://unused"))

    with TestClient(app) as client:
        response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_startup_requires_database_configuration() -> None:
    app = create_app(Settings(database_url=None))

    try:
        with TestClient(app) as client:
            client.get("/api/v1/health/live")
    except RuntimeError as error:
        assert str(error) == "DATABASE_URL must be configured before startup"
    else:
        raise AssertionError("Application started without DATABASE_URL")


def test_readiness_reports_unavailable_dependencies_without_server_error() -> None:
    app = create_app(
        Settings(
            database_url=(
                "postgresql+asyncpg://devsphere:devsphere@127.0.0.1:1/devsphere"
            ),
            redis_url="redis://127.0.0.1:1/0",
        )
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/health/ready")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "checks": {"database": "unavailable", "redis": "unavailable"},
    }
