from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

import app.auth as auth_module
from app.incidents import get_session
from app.main import app
from app.models import Base, User
from app.security import hash_password


def test_login(monkeypatch, token_for):
    monkeypatch.setattr(auth_module, "write_audit", lambda *args: None)
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(
            User(username="asha", password_hash=hash_password("correct-password"), role="analyst")
        )
        session.commit()

    def override_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    try:
        client = TestClient(app)
        good = client.post("/auth/login", data={"username": "asha", "password": "correct-password"})
        assert good.status_code == 200
        assert good.json()["role"] == "analyst"
        bad = client.post("/auth/login", data={"username": "asha", "password": "wrong"})
        assert bad.status_code == 401
    finally:
        app.dependency_overrides.clear()
