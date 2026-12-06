from fastapi import APIRouter, HTTPException
from groq import GroqError
from pydantic import BaseModel, Field

from app.agents import workflow
from app.audit import write_audit

router = APIRouter(tags=["investigate"])


class InvestigateRequest(BaseModel):
    question: str = Field(min_length=5, max_length=500)


@router.post("/investigate")
def investigate(data: InvestigateRequest):
    write_audit("system", "investigation_started", data.question)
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

