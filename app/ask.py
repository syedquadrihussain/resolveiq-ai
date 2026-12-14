from fastapi import APIRouter, Depends, HTTPException
from groq import GroqError
from pydantic import BaseModel, Field

from app.answer import answer_question
from app.ratelimit import limit_by_user
from app.security import get_current_user

router = APIRouter(tags=["ask"])


class AskRequest(BaseModel):
    question: str = Field(min_length=5, max_length=500)


@router.post("/ask", dependencies=[Depends(limit_by_user(20, 3600))])
def ask(data: AskRequest, user: dict = Depends(get_current_user)):
    try:
        return {"answer": answer_question(data.question)}
    except GroqError:
        raise HTTPException(status_code=503, detail="AI service unavailable")
