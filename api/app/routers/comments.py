from fastapi import APIRouter, HTTPException
from psycopg import errors

from app.config import log
from app.db import get_incident_or_404, pool
from app.schemas import NOT_FOUND, Comment, CommentCreate

router = APIRouter(prefix="/api/incidents", tags=["comentarios"])


@router.get("/{incident_id}/comments", response_model=list[Comment], responses=NOT_FOUND)
def list_comments(incident_id: int):
    """Comentarios de una incidencia, del más antiguo al más reciente."""
    with pool.connection() as conn:
        get_incident_or_404(conn, incident_id)
        return conn.execute(
            "SELECT c.*, u.name AS user_name FROM comments c "
            "JOIN users u ON u.id = c.user_id "
            "WHERE c.incident_id = %s ORDER BY c.created_at", (incident_id,),
        ).fetchall()


@router.post("/{incident_id}/comments", response_model=Comment, status_code=201,
             responses=NOT_FOUND)
def add_comment(incident_id: int, data: CommentCreate):
    """Añade un comentario a una incidencia."""
    with pool.connection() as conn:
        get_incident_or_404(conn, incident_id)
        try:
            row = conn.execute(
                "INSERT INTO comments (incident_id, user_id, comment) "
                "VALUES (%s, %s, %s) RETURNING *",
                (incident_id, data.user_id, data.comment),
            ).fetchone()
        except errors.ForeignKeyViolation:
            raise HTTPException(422, "El usuario indicado no existe")
    log.info("Comentario añadido a la incidencia %s", incident_id)
    return row
