from fastapi import FastAPI

app = FastAPI(title="ResolveIQ AI")


@app.get("/health")
def health():
    return {"status": "ok"}
