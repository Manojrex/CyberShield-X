from fastapi.testclient import TestClient
from backend.app.main import app

def test_root_and_health():
    with TestClient(app) as client:
        assert client.get("/").json()["api_docs"] == "/docs"
        assert client.get("/api/health").status_code == 200
        assert client.get("/health").status_code == 200

def test_read_only_telemetry_routes():
    with TestClient(app) as client:
        assert "hostname" in client.get("/api/system").json()
        assert isinstance(client.get("/api/processes").json(), list)
        assert isinstance(client.get("/api/connections").json(), list)

def test_websocket_accepts_connection():
    with TestClient(app) as client:
        with client.websocket_connect("/ws/events") as socket:
            socket.send_text("ping")
