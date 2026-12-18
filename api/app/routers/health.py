import time

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.config import APP_VERSION
from app.metrics import check_db

START_TIME = time.time()

router = APIRouter(prefix="/api", tags=["operación"])


@router.get("/health")
def health():
    db_ok = check_db()
    body = {
        "status": "ok" if db_ok else "degraded",
        "api": "ok",
        "database": "ok" if db_ok else "error",
        "version": APP_VERSION,
        "uptime_seconds": round(time.time() - START_TIME),
    }
    return JSONResponse(body, status_code=200 if db_ok else 503)
