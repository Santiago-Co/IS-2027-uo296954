from fastapi import HTTPException
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import DATABASE_URL

pool = ConnectionPool(
    DATABASE_URL,
    min_size=1,
    max_size=10,
    timeout=5,
    open=False,
    kwargs={"row_factory": dict_row},
    check=ConnectionPool.check_connection,
)


def get_incident_or_404(conn, incident_id: int):
    """Devuelve la incidencia o lanza 404. La usan los routers de incidencias y comentarios."""
    row = conn.execute("SELECT * FROM incidents WHERE id = %s", (incident_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Incidencia no encontrada")
    return row
