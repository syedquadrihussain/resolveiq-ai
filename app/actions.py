import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from langgraph.types import Command
from pydantic import BaseModel, Field

import app.pending as pending
from app.approval import get_workflow
from app.audit import write_audit
from app.security import get_current_user, require_role

router = APIRouter(prefix="/actions", tags=["actions"])


class ActionRequest(BaseModel):
    request: str = Field(min_length=5, max_length=200)


class Decision(BaseModel):
    decision: Literal["approve", "reject"]


@router.post("", status_code=201)
def create_action(data: ActionRequest, user: dict = Depends(get_current_user)):
    action_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": action_id}}
    get_workflow().invoke(
        {"request": data.request, "requested_by": user["username"]}, config
    )
    pending.add_pending(action_id, data.request, user["username"])
    return {"id": action_id, "status": "waiting_for_approval", "request": data.request}


@router.get("")
def list_pending(user: dict = Depends(get_current_user)):
    return pending.list_pending()


@router.post("/{action_id}/decision")
def decide(action_id: str, data: Decision, user: dict = Depends(require_role("reviewer"))):
    item = pending.get_pending(action_id)
    if item is None:
        raise HTTPException(status_code=404, detail="No pending action with this id")
    if item["requested_by"] == user["username"]:
        write_audit(user["username"], "self_approval_blocked", item["request"])
        raise HTTPException(status_code=403, detail="You cannot decide your own request")
    config = {"configurable": {"thread_id": action_id}}
    result = get_workflow().invoke(
        Command(resume={"decision": data.decision, "by": user["username"]}), config
    )
    pending.remove_pending(action_id)
    return {
        "id": action_id,
        "status": "approved" if result["approved"] else "rejected",
        "result": result["result"],
    }