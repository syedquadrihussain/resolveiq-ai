from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Incident
from app.ratelimit import limit_by_user
from app.security import get_current_user

router = APIRouter(prefix="/incidents", tags=["incidents"], dependencies=[Depends(get_current_user)])


def get_session():
    with Session(engine) as session:
        yield session


class IncidentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5)
    priority: Literal["low", "medium", "high"]


class IncidentOut(IncidentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    created_at: datetime


@router.post("", response_model=IncidentOut, status_code=201, dependencies=[Depends(limit_by_user(30, 3600))])
def create_incident(data: IncidentCreate, session: Session = Depends(get_session)):
    incident = Incident(**data.model_dump())
    session.add(incident)
    session.commit()
    session.refresh(incident)
    return incident


@router.get("", response_model=list[IncidentOut])
def list_incidents(session: Session = Depends(get_session)):
    return session.scalars(select(Incident).order_by(Incident.id.desc())).all()
