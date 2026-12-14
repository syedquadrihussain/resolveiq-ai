from fastapi import APIRouter, Depends, HTTPException
from app.ratelimit import limit_by_user
from groq import GroqError
from pydantic import BaseModel, Field

from app.agents import workflow
from app.audit import write_audit
from app.security import get_current_user

router = APIRouter(tags=["investigate"])


class InvestigateRequest(BaseModel):
    question: str = Field(min_length=5, max_length=500)


@router.post("/investigate", dependencies=[Depends(limit_by_user(20, 3600))])
def investigate(data: InvestigateRequest, user: dict = Depends(get_current_user)):
    write_audit(user["username"], "investigation_started", data.question)
    try:
        result = workflow.invoke({"question": data.question})
    except GroqError:
        raise HTTPException(status_code=503, detail="AI service unavailable")
    return {
        "service": result.get("service"),
        "logs": result.get("logs"),
        "resolution": result.get("resolution"),
        "sources": result.get("sources", []),
    }
