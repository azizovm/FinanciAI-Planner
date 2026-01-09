from fastapi.testclient import TestClient

from src.main import app


def test_health_ok():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_ui_index_serves_html():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers.get("content-type", "")
    # Basic marker so we know template rendered
    assert "FinAI Planner" in r.text
    assert "/static/app.js" in r.text

