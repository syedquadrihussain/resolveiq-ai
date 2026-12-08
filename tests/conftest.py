import pytest

import app.actions as actions
import app.security as security


@pytest.fixture
def audit_calls(monkeypatch):
    calls = []

    def record(*args):
        calls.append(args)

    monkeypatch.setattr(security, "write_audit", record)
    monkeypatch.setattr(actions, "write_audit", record)
    return calls


@pytest.fixture
def token_for(monkeypatch, audit_calls):
    monkeypatch.setattr(security, "SECRET_KEY", "x" * 40)

    def make(username, role):
        return {"Authorization": f"Bearer {security.create_token(username, role)}"}

    return make
