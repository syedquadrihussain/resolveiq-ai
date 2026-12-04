from fastapi import FastAPI

from app.database import check_db

app = FastAPI(title="ResolveIQ AI")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/health/db")
def health_db():
    check_db()
    return {"database": "ok"}
