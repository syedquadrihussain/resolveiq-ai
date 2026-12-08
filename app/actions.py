import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from langgraph.types import Command
from pydantic import BaseModel, Field

from app.approval import approval_workflow
from app.audit import write_audit
from app.security import get_current_user, require_role

router = APIRouter(prefix="/actions", tags=["actions"])

PENDING: dict[str, dict] = {}


class ActionRequest(BaseModel):
    request: str = Field(min_length=5, max_length=200)


class Decision(BaseModel):
    decision: Literal["approve", "reject"]


@router.post("", status_code=201)
def create_action(data: ActionRequest, user: dict = Depends(get_current_user)):
    action_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": action_id}}
    approval_workflow.invoke(
        {"request": data.request, "requested_by": user["username"]}, config
    )
    PENDING[action_id] = {"request": data.request, "requested_by": user["username"]}
    return {"id": action_id, "status": "waiting_for_approval", "request": data.request}


@router.get("")
def list_pending(user: dict = Depends(get_current_user)):
    return [
        {"id": key, "request": value["request"], "requested_by": value["requested_by"]}
        for key, value in PENDING.items()
    ]


@router.post("/{action_id}/decision")
def decide(action_id: str, data: Decision, user: dict = Depends(require_role("reviewer"))):
    if action_id not in PENDING:
        raise HTTPException(status_code=404, detail="No pending action with this id")
    if PENDING[action_id]["requested_by"] == user["username"]:
        write_audit(user["username"], "self_approval_blocked", PENDING[action_id]["request"])
        raise HTTPException(status_code=403, detail="You cannot decide your own request")
    config = {"configurable": {"thread_id": action_id}}
    result = approval_workflow.invoke(
        Command(resume={"decision": data.decision, "by": user["username"]}), config
    )
    PENDING.pop(action_id)
    return {
        "id": action_id,
        "status": "approved" if result["approved"] else "rejected",
        "result": result["result"],
    }

