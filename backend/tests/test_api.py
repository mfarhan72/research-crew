import pytest
import json
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-test")
    from app.main import app
    return TestClient(app)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data


def test_research_history_empty(client):
    response = client.get("/api/research/history")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_research_result_not_found(client):
    response = client.get("/api/research/nonexistent-id/result")
    assert response.status_code == 404


def test_stream_research_invalid_query(client):
    response = client.get("/api/research/stream?query=a")
    assert response.status_code == 422


def test_stream_research_company_mode(client):
    mock_result = MagicMock()
    mock_result.raw = "# Apple Inc — Intelligence Report\n\nApple is a technology company.\n\nhttps://apple.com"

    with patch("app.crews.company_crew.run_company_research", return_value=mock_result):
        with client.stream("GET", "/api/research/stream?query=Apple&mode=company") as response:
            assert response.status_code == 200
            assert "text/event-stream" in response.headers["content-type"]
            events = []
            for line in response.iter_lines():
                if line.startswith("data: "):
                    events.append(json.loads(line[6:]))
                    if any(e.get("type") in ("done", "report_ready") for e in events):
                        break
            types = {e["type"] for e in events}
            assert "research_start" in types
