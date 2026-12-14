from fastapi import APIRouter, Depends, HTTPException
from app.ratelimit import limit_by_ip
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.audit import write_audit
from app.incidents import get_session
from app.models import User
from app.security import create_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", dependencies=[Depends(limit_by_ip(10, 300))])
def login(form: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = session.scalars(select(User).where(User.username == form.username)).first()
    if not user or not verify_password(form.password, user.password_hash):
        write_audit(form.username[:50], "login_failed")
        raise HTTPException(status_code=401, detail="Wrong username or password")
    write_audit(user.username, "login_ok")
    return {
        "access_token": create_token(user.username, user.role),
        "token_type": "bearer",
        "username": user.username,
        "role": user.role,
    }
