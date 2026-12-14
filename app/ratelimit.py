import time
from collections import defaultdict, deque

from fastapi import Depends, HTTPException, Request

from app.security import get_current_user

_hits = defaultdict(deque)


def _check(key, max_calls, per_seconds):
    now = time.monotonic()
    hits = _hits[key]
    while hits and now - hits[0] > per_seconds:
        hits.popleft()
    if len(hits) >= max_calls:
        raise HTTPException(status_code=429, detail="Too many requests, please try again later")
    hits.append(now)


def limit_by_ip(max_calls, per_seconds):
    def dependency(request: Request):
        ip = request.client.host if request.client else "unknown"
        _check((request.url.path, "ip", ip), max_calls, per_seconds)

    return dependency


def limit_by_user(max_calls, per_seconds):
    def dependency(request: Request, user: dict = Depends(get_current_user)):
        _check((request.url.path, "user", user["username"]), max_calls, per_seconds)

    return dependency


def reset():
    _hits.clear()