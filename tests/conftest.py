import pytest

import app.actions as actions
import app.pending as pending
import app.security as security


@pytest.fixture(autouse=True)
def memory_storage(monkeypatch):
    monkeypatch.setenv("APPROVAL_STORAGE", "memory")
    pending.clear_memory()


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


@pytest.fixture(autouse=True)
def reset_rate_limits():
    import app.ratelimit as ratelimit

    ratelimit.reset()