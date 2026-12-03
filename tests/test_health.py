from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check_all_dependencies_healthy(monkeypatch):
    monkeypatch.setattr(
        "app.main.test_database_connection",
        lambda: 1,
    )
    monkeypatch.setattr(
        "app.main.check_redis_connection",
        lambda: True,
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "healthy",
        "redis": "healthy",
    }


def test_health_check_database_unhealthy(monkeypatch):
    def database_failure():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        "app.main.test_database_connection",
        database_failure,
    )
    monkeypatch.setattr(
        "app.main.check_redis_connection",
        lambda: True,
    )

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["status"] == "unhealthy"
    assert response.json()["database"] == "unhealthy"
    assert response.json()["redis"] == "healthy"


def test_health_check_redis_unhealthy(monkeypatch):
    monkeypatch.setattr(
        "app.main.test_database_connection",
        lambda: 1,
    )

    def redis_failure():
        raise Exception("Redis unavailable")

    monkeypatch.setattr(
        "app.main.check_redis_connection",
        redis_failure,
    )

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["status"] == "unhealthy"
    assert response.json()["database"] == "healthy"
    assert response.json()["redis"] == "unhealthy"