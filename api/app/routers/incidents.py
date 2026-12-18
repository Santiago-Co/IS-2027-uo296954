from typing import Optional

from fastapi import APIRouter, HTTPException, Response
from psycopg import sql

from app.config import log
from app.db import get_incident_or_404, pool
from app.schemas import NOT_FOUND, Incident, IncidentCreate, IncidentUpdate, Status

router = APIRouter(prefix="/api/incidents", tags=["incidencias"])


@router.get("", response_model=list[Incident])
def list_incidents(status: Optional[Status] = None):
    """Lista las incidencias (filtro opcional ?status=open)."""
    query, params = "SELECT * FROM incidents", []
    if status:
        query += " WHERE status = %s"
        params.append(status)
    with pool.connection() as conn:
        return conn.execute(query + " ORDER BY id DESC", params).fetchall()


@router.get("/{incident_id}", response_model=Incident, responses=NOT_FOUND)
def get_incident(incident_id: int):
    """Devuelve una incidencia."""
    with pool.connection() as conn:
        return get_incident_or_404(conn, incident_id)


@router.post("", response_model=Incident, status_code=201)
def create_incident(data: IncidentCreate):
    """Crea una incidencia."""
    with pool.connection() as conn:
        row = conn.execute(
            "INSERT INTO incidents (title, description, priority, status) "
            "VALUES (%s, %s, %s, %s) RETURNING *",
            (data.title, data.description, data.priority, data.status),
        ).fetchone()
    log.info("Incidencia %s creada", row["id"])
    return row


@router.put("/{incident_id}", response_model=Incident, responses=NOT_FOUND)
def update_incident(incident_id: int, data: IncidentUpdate):
    """Modifica una incidencia (título, descripción, prioridad y/o estado)."""
    fields = data.model_dump(exclude_none=True)
    if not fields:
        raise HTTPException(400, "No se ha indicado ningún campo a modificar")
    assignments = sql.SQL(", ").join(
        sql.SQL("{} = %s").format(sql.Identifier(k)) for k in fields)
    query = sql.SQL("UPDATE incidents SET {} WHERE id = %s RETURNING *").format(assignments)
    with pool.connection() as conn:
        row = conn.execute(query, [*fields.values(), incident_id]).fetchone()
    if row is None:
        raise HTTPException(404, "Incidencia no encontrada")
    log.info("Incidencia %s modificada: %s", incident_id, fields)
    return row


@router.delete("/{incident_id}", status_code=204, responses=NOT_FOUND)
def delete_incident(incident_id: int):
    """Elimina una incidencia y sus comentarios."""
    with pool.connection() as conn:
        cur = conn.execute("DELETE FROM incidents WHERE id = %s", (incident_id,))
    if cur.rowcount == 0:
        raise HTTPException(404, "Incidencia no encontrada")
    log.info("Incidencia %s eliminada", incident_id)
    return Response(status_code=204)
