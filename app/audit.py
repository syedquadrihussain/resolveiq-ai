from sqlalchemy.orm import Session

from app.database import engine
from app.models import AuditLog


def write_audit(actor: str, action: str, details: str = ""):
    with Session(engine) as session:
        session.add(AuditLog(actor=actor, action=action, details=details))
        session.commit()
