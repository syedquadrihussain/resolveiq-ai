from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

import app.main as main


def test_health_db_when_database_is_down(monkeypatch):
    def broken_db():
        raise SQLAlchemyError("down")

    monkeypatch.setattr(main, "check_db", broken_db)
    response = TestClient(main.app).get("/health/db")
    assert response.status_code == 503
