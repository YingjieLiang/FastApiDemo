from fastapi.testclient import TestClient


def test_root_endpoint(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["docs"] == "/docs"
    assert body["redoc"] == "/redoc"
    assert body["health"] == "/api/v1/health"
    assert "X-Process-Time" in response.headers


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "status": "ok",
        "app": "FastAPI Practice Demo",
        "version": "0.1.0",
    }
    assert "X-Process-Time" in response.headers
