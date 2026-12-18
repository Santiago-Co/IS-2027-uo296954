from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from psycopg_pool import PoolTimeout

from app.config import APP_VERSION, log
from app.db import pool
from app.routers import comments, incidents, users


from app import metrics
from app.routers import health


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool.open()
    log.info("ServiceDesk API iniciada")
    yield
    pool.close()
    log.info("ServiceDesk API detenida")


app = FastAPI(
    title="ServiceDesk API",
    version=APP_VERSION,
    description="API REST para la gestión de incidencias del servicio ServiceDesk.",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)


@app.exception_handler(PoolTimeout)
@app.exception_handler(psycopg.OperationalError)
async def db_unavailable(request, exc):
    log.error("Base de datos no disponible: %s", exc)
    return JSONResponse({"detail": "Base de datos no disponible"}, status_code=503)


app.include_router(incidents.router)
app.include_router(comments.router)
app.include_router(users.router)

app.middleware("http")(metrics.prometheus_middleware)
app.include_router(metrics.router)
app.include_router(health.router)
