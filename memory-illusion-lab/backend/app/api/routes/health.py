"""Health-check endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.connection import get_db, check_connection
from app.core.config import get_settings

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    db_ok    = check_connection()
    return {
        "status":      "ok" if db_ok else "degraded",
        "app":         settings.app_name,
        "version":     settings.app_version,
        "database":    "connected" if db_ok else "unavailable",
    }


@router.get("/health/models")
def model_health():
    """Check which ML models are loaded."""
    from app.services.model_service import _cache
    return {
        "gru":            "gru"            in _cache,
        "rf_pre_recall":  "rf_pre_recall"  in _cache,
        "rf_post_recall": "rf_post_recall" in _cache,
        "word2idx":       "word2idx"       in _cache,
        "drm_wordlists":  "drm_wordlists"  in _cache,
    }
