import pytest
from fastapi.testclient import TestClient
from backend_api import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "share-tool-dashboard"

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data

def test_diagnostics():
    response = client.get("/api/diagnostics")
    assert response.status_code == 200
    data = response.json()
    assert "services" in data
    assert "ports" in data
    assert "git_status" in data
    assert "workspace_dir" in data
    assert data["version"] == "1.1.0"

def test_get_logs():
    response = client.get("/api/logs")
    assert response.status_code == 200
    data = response.json()
    assert "logs" in data
    assert "total" in data

def test_unknown_service_start():
    response = client.post("/api/services/nonexistent/start")
    assert response.status_code == 404
    assert "Unknown service" in response.json()["detail"]

def test_stop_nonexistent_service():
    response = client.post("/api/services/nonexistent/stop")
    assert response.status_code == 404
    assert "not running" in response.json()["detail"]
