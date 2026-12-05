from fastapi import APIRouter, HTTPException
from groq import GroqError
from pydantic import BaseModel, Field

from app.answer import answer_question

router = APIRouter(tags=["ask"])


class AskRequest(BaseModel):
    question: str = Field(min_length=5, max_length=500)


@router.post("/ask")
def ask(data: AskRequest):
    try:
        return {"answer": answer_question(data.question)}
    except GroqError:
        raise HTTPException(status_code=503, detail="AI service unavailable")
