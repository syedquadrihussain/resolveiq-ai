import uuid
from typing import Literal

from fastapi import APIRouter, HTTPException
from langgraph.types import Command
from pydantic import BaseModel, Field

from app.approval import approval_workflow

router = APIRouter(prefix="/actions", tags=["actions"])

PENDING: dict[str, str] = {}


class ActionRequest(BaseModel):
    request: str = Field(min_length=5, max_length=200)


class Decision(BaseModel):
    decision: Literal["approve", "reject"]


@router.post("", status_code=201)
def create_action(data: ActionRequest):
    action_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": action_id}}
    approval_workflow.invoke({"request": data.request}, config)
    PENDING[action_id] = data.request
    return {"id": action_id, "status": "waiting_for_approval", "request": data.request}


@router.get("")
def list_pending():
    return [{"id": key, "request": value} for key, value in PENDING.items()]


@router.post("/{action_id}/decision")
def decide(action_id: str, data: Decision):
    if action_id not in PENDING:
        raise HTTPException(status_code=404, detail="No pending action with this id")
    config = {"configurable": {"thread_id": action_id}}
    result = approval_workflow.invoke(Command(resume=data.decision), config)
    PENDING.pop(action_id)
    return {
        "id": action_id,
        "status": "approved" if result["approved"] else "rejected",
        "result": result["result"],
    }
