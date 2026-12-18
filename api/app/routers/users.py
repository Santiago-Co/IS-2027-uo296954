from fastapi import APIRouter

from app.db import pool
from app.schemas import User

router = APIRouter(prefix="/api/users", tags=["usuarios"])


@router.get("", response_model=list[User])
def list_users():
    """Usuarios (para elegir el autor de un comentario)."""
    with pool.connection() as conn:
        return conn.execute("SELECT * FROM users ORDER BY id").fetchall()
