from fastapi.testclient import TestClient

import app.approval as approval
from app.main import app


def test_approval_flow(monkeypatch, token_for, audit_calls):
    monkeypatch.setattr(approval, "write_audit", lambda *args: None)
    client = TestClient(app)
    analyst = token_for("asha", "analyst")
    reviewer = token_for("ravi", "reviewer")
    body = {"request": "Unlock account for user ravi"}

    assert client.post("/actions", json=body).status_code == 401
    created = client.post("/actions", json=body, headers=analyst).json()
    url = f"/actions/{created['id']}/decision"

    assert client.post(url, json={"decision": "approve"}, headers=analyst).status_code == 403
    assert any(c[0] == "asha" and c[1] == "permission_denied" for c in audit_calls)
    assert client.post(url, json={"decision": "reject"}, headers=reviewer).json()["status"] == "rejected"
    assert client.post(url, json={"decision": "approve"}, headers=reviewer).status_code == 404


def test_reviewer_cannot_decide_own_request(monkeypatch, token_for, audit_calls):
    monkeypatch.setattr(approval, "write_audit", lambda *args: None)
    client = TestClient(app)
    reviewer = token_for("ravi", "reviewer")
    created = client.post(
        "/actions", json={"request": "Restart payment service"}, headers=reviewer
    ).json()
    url = f"/actions/{created['id']}/decision"
    assert client.post(url, json={"decision": "approve"}, headers=reviewer).status_code == 403
    assert any(c[1] == "self_approval_blocked" for c in audit_calls)
