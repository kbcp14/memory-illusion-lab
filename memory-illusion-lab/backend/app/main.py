"""
Memory Illusion Lab — FastAPI Application Entry Point
======================================================

Startup sequence:
  1. Create all database tables (SQLite dev / PostgreSQL prod)
  2. Preload all ML models into memory once
  3. Mount all API routers

Swagger UI:   http://localhost:8000/docs
ReDoc:        http://localhost:8000/redoc
"""
from __future__ import annotations
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ── Ensure ml/ is on path so train_gru.py can be imported ─────────────────────
_PROJECT = Path(__file__).resolve().parent.parent.parent   # memory-illusion-lab/
_ML_TRAIN = _PROJECT / "ml" / "training"
if str(_ML_TRAIN) not in sys.path:
    sys.path.insert(0, str(_ML_TRAIN))

# ── Local imports ──────────────────────────────────────────────────────────────
from app.core.config import get_settings
from app.database.connection import create_all_tables
from app.services.model_service import preload_all_models
from app.api.routes import health, predictions, experiments, analytics, models

logging.basicConfig(
    level   = logging.INFO,
    format  = "%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
    datefmt = "%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ── Lifespan (startup / shutdown) ──────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logger.info("Starting %s v%s", settings.app_name, settings.app_version)

    # 1. Database
    logger.info("Initialising database tables …")
    create_all_tables()
    logger.info("Database ready.")

    # 2. ML Models
    logger.info("Preloading ML models …")
    status = preload_all_models()
    for name, ok in status.items():
        icon = "✓" if ok else "✗"
        logger.info("  %s  %s", icon, name)

    gru_ok = status.get("gru", False)
    if not gru_ok:
        logger.warning(
            "GRU model failed to load — /api/predict/false-recall will return 503. "
            "Ensure gru_pre_recall.pt exists in ml/artifacts/."
        )

    logger.info("Startup complete. Docs at http://localhost:8000/docs")
    yield

    logger.info("Shutting down …")


# ── App factory ────────────────────────────────────────────────────────────────
settings = get_settings()

app = FastAPI(
    title       = settings.app_name,
    description = (
        "Research backend for the Memory Illusion Lab — a cognitive psychology platform "
        "that investigates DRM false memory formation using deep learning.\n\n"
        "**Dataset**: 488-participant OSF DRM study (Mak, 2024; DOI: 10.5334/jopd.98)\n\n"
        "**Primary model**: GRU sequence model (pre-recall ROC-AUC = 0.610)\n\n"
        "⚠ All predictions are experimental research estimates and are NOT psychological diagnoses."
    ),
    version     = settings.app_version,
    lifespan    = lifespan,
    docs_url    = "/docs",
    redoc_url   = "/redoc",
)

# ── CORS ───────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins     = settings.cors_origins,
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(health.router)
app.include_router(predictions.router)
app.include_router(experiments.router)
app.include_router(analytics.router)
app.include_router(models.router)


@app.get("/", tags=["root"])
def root():
    return {
        "app":     settings.app_name,
        "version": settings.app_version,
        "docs":    "/docs",
        "health":  "/api/health",
    }
