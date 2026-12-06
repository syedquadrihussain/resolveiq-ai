from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

import app.audit as audit
from app.models import AuditLog, Base


def test_write_audit(monkeypatch):
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    monkeypatch.setattr(audit, "engine", engine)
    audit.write_audit("system", "test_action", "hello")
    with Session(engine) as session:
        row = session.scalars(select(AuditLog)).one()
    assert row.action == "test_action"
