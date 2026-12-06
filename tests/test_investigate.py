from fastapi.testclient import TestClient

import app.investigate as investigate
from app.main import app


class FakeWorkflow:
    def invoke(self, state):
        return {
            "service": "payment-api",
            "logs": "ERROR test",
            "resolution": "Check the database. [payment-api.md]",
            "sources": ["payment-api.md"],
        }


def test_investigate(monkeypatch):
    monkeypatch.setattr(investigate, "write_audit", lambda *args: None)
    monkeypatch.setattr(investigate, "workflow", FakeWorkflow())
    client = TestClient(app)
    response = client.post("/investigate", json={"question": "Payment API shows error 500"})
    assert response.json()["service"] == "payment-api"
    assert response.json()["sources"] == ["payment-api.md"]
    assert client.post("/investigate", json={"question": "hi"}).status_code == 422
