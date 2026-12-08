import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError
from pwdlib import PasswordHash

from app.audit import write_audit

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "")
ALGORITHM = "HS256"
TOKEN_MINUTES = 60

password_hasher = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hasher.verify(password, hashed)


def create_token(username: str, role: str) -> str:
    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is missing in .env")
    expires = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES)
    payload = {"sub": username, "role": role, "exp": expires}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)):
    if not SECRET_KEY:
        raise HTTPException(status_code=500, detail="Server is not configured")
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return {"username": data["sub"], "role": data["role"]}


def require_role(*roles):
    def checker(request: Request, user: dict = Depends(get_current_user)):
        if user["role"] not in roles:
            write_audit(
                user["username"],
                "permission_denied",
                f"{request.method} {request.url.path} as {user['role']}",
            )
            raise HTTPException(status_code=403, detail="Your role cannot do this")
        return user

    return checker
