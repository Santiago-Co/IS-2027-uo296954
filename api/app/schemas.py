from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

Priority = Literal["low", "medium", "high", "critical"]
Status = Literal["open", "in_progress", "resolved", "closed"]

NOT_FOUND = {404: {"description": "Incidencia no encontrada"}}


class IncidentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None
    priority: Priority = "medium"
    status: Status = "open"

    model_config = {"json_schema_extra": {"examples": [{
        "title": "La impresora de la planta 2 no imprime",
        "description": "Muestra 'atasco de papel' aunque no hay papel atascado",
        "priority": "high"}]}}


class IncidentUpdate(BaseModel):
    """Solo se modifican los campos que se envían."""
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    priority: Optional[Priority] = None
    status: Optional[Status] = None


class Incident(IncidentCreate):
    id: int
    created_at: datetime
    updated_at: datetime


class CommentCreate(BaseModel):
    user_id: int
    comment: str = Field(min_length=1)


class Comment(CommentCreate):
    id: int
    incident_id: int
    user_name: Optional[str] = None
    created_at: datetime


class User(BaseModel):
    id: int
    name: str
    email: str
