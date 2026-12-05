from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.incidents import get_session
from app.main import app
from app.models import Base


def test_create_and_list_incidents():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    def override_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    try:
        client = TestClient(app)
        data = {"title": "VPN issue", "description": "VPN is not connecting", "priority": "high"}
        assert client.post("/incidents", json=data).status_code == 201
        assert client.get("/incidents").json()[0]["title"] == "VPN issue"
        assert client.post("/incidents", json={**data, "priority": "urgent"}).status_code == 422
    finally:
        app.dependency_overrides.clear()
