import pytest

import app.security as security


@pytest.fixture
def token_for(monkeypatch):
    monkeypatch.setattr(security, "SECRET_KEY", "x" * 40)

    def make(username, role):
        return {"Authorization": f"Bearer {security.create_token(username, role)}"}

    return make
