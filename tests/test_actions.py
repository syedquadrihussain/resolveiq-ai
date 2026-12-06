from fastapi.testclient import TestClient

import app.approval as approval
from app.main import app


def test_approval_flow(monkeypatch):
    monkeypatch.setattr(approval, "write_audit", lambda *args: None)
    client = TestClient(app)
    created = client.post("/actions", json={"request": "Unlock account for user ravi"}).json()
    assert created["status"] == "waiting_for_approval"
    url = f"/actions/{created['id']}/decision"
    assert client.post(url, json={"decision": "reject"}).json()["status"] == "rejected"
    assert client.post(url, json={"decision": "approve"}).status_code == 404
    assert client.post("/actions", json={"request": "hi"}).status_code == 422
