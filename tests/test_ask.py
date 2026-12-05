from fastapi.testclient import TestClient

import app.ask as ask_module
from app.main import app


def test_ask(monkeypatch):
    monkeypatch.setattr(ask_module, "answer_question", lambda q: "Restart the VPN client.")
    client = TestClient(app)
    response = client.post("/ask", json={"question": "VPN is not working"})
    assert response.json() == {"answer": "Restart the VPN client."}
    assert client.post("/ask", json={"question": "hi"}).status_code == 422
