import os

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import PendingAction

_memory: dict[str, dict] = {}


def use_memory():
    return os.getenv("APPROVAL_STORAGE", "postgres") == "memory"


def clear_memory():
    _memory.clear()


def add_pending(action_id, request, requested_by):
    if use_memory():
        _memory[action_id] = {"request": request, "requested_by": requested_by}
        return
    with Session(engine) as session:
        session.add(
            PendingAction(id=action_id, request=request, requested_by=requested_by)
        )
        session.commit()


def list_pending():
    if use_memory():
        return [
            {"id": key, "request": value["request"], "requested_by": value["requested_by"]}
            for key, value in _memory.items()
        ]
    with Session(engine) as session:
        rows = session.scalars(
            select(PendingAction).order_by(PendingAction.created_at)
        ).all()
        return [
            {"id": row.id, "request": row.request, "requested_by": row.requested_by}
            for row in rows
        ]


def get_pending(action_id):
    if use_memory():
        return _memory.get(action_id)
    with Session(engine) as session:
        row = session.get(PendingAction, action_id)
        if row is None:
            return None
        return {"request": row.request, "requested_by": row.requested_by}


def remove_pending(action_id):
    if use_memory():
        _memory.pop(action_id, None)
        return
    with Session(engine) as session:
        row = session.get(PendingAction, action_id)
        if row is not None:
            session.delete(row)
            session.commit()