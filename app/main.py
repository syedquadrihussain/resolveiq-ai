import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from app.actions import router as actions_router
from app.auth import router as auth_router
from app.ask import router as ask_router
from app.database import check_db
from app.investigate import router as investigate_router
from app.incidents import router as incidents_router

ALLOWED_ORIGINS = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",") if o.strip()]

app = FastAPI(title="ResolveIQ AI")
app.include_router(incidents_router)
app.include_router(ask_router)
app.include_router(actions_router)
app.include_router(auth_router)
app.include_router(investigate_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/health/db")
def health_db():
    try:
        check_db()
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"database": "ok"}






