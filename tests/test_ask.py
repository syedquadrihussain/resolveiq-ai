from fastapi.testclient import TestClient

import app.ask as ask_module
from app.main import app


def test_ask(monkeypatch, token_for):
    monkeypatch.setattr(ask_module, "answer_question", lambda q: "Restart the VPN client.")
    client = TestClient(app)
    headers = token_for("asha", "analyst")
    assert client.post("/ask", json={"question": "VPN is not working"}).status_code == 401
    response = client.post("/ask", json={"question": "VPN is not working"}, headers=headers)
    assert response.json() == {"answer": "Restart the VPN client."}
    assert client.post("/ask", json={"question": "hi"}, headers=headers).status_code == 422