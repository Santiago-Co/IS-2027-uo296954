import re
import time

from fastapi import APIRouter, Request, Response
from prometheus_client import (CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, Info,
                               generate_latest)

from app.config import APP_VERSION, log
from app.db import pool

REQUESTS = Counter("servicedesk_http_requests_total", "Peticiones HTTP recibidas",
                   ["method", "path", "status"])
LATENCY = Histogram("servicedesk_http_request_duration_seconds",
                    "Tiempo de respuesta de la API (segundos)", ["method", "path"],
                    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5))
IN_PROGRESS = Gauge("servicedesk_http_requests_in_progress", "Peticiones en curso")
DB_UP = Gauge("servicedesk_db_up", "1 si la base de datos responde, 0 si no")
Info("servicedesk_app", "Información de la aplicación").info({"version": APP_VERSION})

router = APIRouter()


_patterns: list[tuple[re.Pattern, str]] = []


def route_template(request: Request) -> str:
    """Plantilla de la ruta (/api/incidents/{incident_id}) para no crear una serie
    temporal distinta por cada id (cardinalidad controlada).

    Las plantillas se sacan de la especificación OpenAPI, que ya incluye el prefijo
    de cada router. Así funciona igual en cualquier versión de FastAPI."""
    if not _patterns:
        app = request.app
        templates = list(app.openapi()["paths"]) + [app.docs_url, app.redoc_url, app.openapi_url]
        for t in templates:
            parts = re.split(r"\{[^}]+\}", t)
            _patterns.append((re.compile("^" + "[^/]+".join(map(re.escape, parts)) + "$"), t))
    for regex, template in _patterns:
        if regex.match(request.url.path):
            return template
    return "unmatched"


async def prometheus_middleware(request: Request, call_next):
    """Se registra en main.py con app.middleware("http")(...)."""
    if request.url.path == "/metrics":
        return await call_next(request)
    IN_PROGRESS.inc()
    start = time.perf_counter()
    status = "500"
    try:
        response = await call_next(request)
        status = str(response.status_code)
        return response
    finally:
        path = route_template(request)
        REQUESTS.labels(request.method, path, status).inc()
        LATENCY.labels(request.method, path).observe(time.perf_counter() - start)
        IN_PROGRESS.dec()


def check_db() -> bool:
    """Ejecuta SELECT 1 con un tiempo máximo de 2 s y actualiza la métrica servicedesk_db_up."""
    try:
        with pool.connection(timeout=2) as conn:
            conn.execute("SELECT 1")
        DB_UP.set(1)
        return True
    except Exception as exc:
        log.warning("Health check: base de datos no disponible (%s)", exc)
        DB_UP.set(0)
        return False


@router.get("/metrics", include_in_schema=False)
def metrics():
    """Métricas en formato Prometheus."""
    check_db()
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
