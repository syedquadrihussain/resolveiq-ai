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


def test_investigate(monkeypatch, token_for):
    monkeypatch.setattr(investigate, "write_audit", lambda *args: None)
    monkeypatch.setattr(investigate, "workflow", FakeWorkflow())
    client = TestClient(app)
    body = {"question": "Payment API shows error 500"}
    assert client.post("/investigate", json=body).status_code == 401
    response = client.post("/investigate", json=body, headers=token_for("asha", "analyst"))
    assert response.json()["service"] == "payment-api"
    assert response.json()["sources"] == ["payment-api.md"]
