import pytest
from fastapi.testclient import TestClient

from app.database import check_db_health


def test_root_endpoint(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["environment"] == "testing"
    assert data["version"] == "1.0.0"
    assert data["status"] == "running"
    assert "service" in data


def test_health_check_ok(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert data["environment"] == "testing"
    assert data["version"] == "1.0.0"


def test_health_check_unhealthy(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    def _fail(_db: object) -> bool:
        return False

    monkeypatch.setattr("app.main.check_db_health", _fail)
    response = client.get("/health")
    assert response.status_code == 503
    data = response.json()
    assert data["status"] == "unhealthy"
    assert data["database"] == "disconnected"


def test_check_db_health_handles_exception() -> None:
    class BrokenSession:
        def execute(self, _stmt: object) -> None:
            raise RuntimeError("database unavailable")

    assert check_db_health(BrokenSession()) is False  # type: ignore[arg-type]


def test_metrics_endpoint(client: TestClient) -> None:
    client.get("/")
    client.get("/unknown-path")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text
    assert "http_request_duration_seconds" in response.text
    assert "http_active_connections" in response.text


def test_simulate_error_endpoint(client: TestClient) -> None:
    response = client.get("/api/v1/simulate-error")
    assert response.status_code == 500
    assert response.json()["detail"] == "Simulated internal server error"
