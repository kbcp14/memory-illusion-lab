"""
Memory Illusion Lab — Application Configuration
Reads all settings from environment variables with safe defaults.
"""
from __future__ import annotations
import os
from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


# Resolve project root (backend/app/core/config.py → memory-illusion-lab/)
_HERE       = Path(__file__).resolve()
_BACKEND    = _HERE.parents[2]             # backend/
_PROJECT    = _BACKEND.parent              # memory-illusion-lab/
ML_ARTIFACTS = _PROJECT / "ml" / "artifacts"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_BACKEND / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── App ────────────────────────────────────────────────────────────────
    app_name:    str  = "Memory Illusion Lab API"
    app_version: str  = "3.0.0"
    debug:       bool = False

    # ── Database ───────────────────────────────────────────────────────────
    database_url: str = f"sqlite:///{_BACKEND / 'memory_illusion_lab.db'}"

    # ── CORS ───────────────────────────────────────────────────────────────
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173", "*"]

    # ── ML Artifacts ───────────────────────────────────────────────────────
    ml_artifacts_dir: str = str(ML_ARTIFACTS)

    # ── Model thresholds (from Phase 2 validation) ─────────────────────────
    gru_threshold:          float = 0.5031
    rf_pre_threshold:       float = 0.4677
    rf_post_threshold:      float = 0.5714
    ffnn_pre_threshold:     float = 0.5
    ffnn_post_threshold:    float = 0.5

    # ── DRM experiment config ──────────────────────────────────────────────
    drm_list_size:     int = 8     # studied words per list
    drm_n_lists:       int = 20    # DRM lists per participant
    max_recall_words:  int = 200   # safety limit on recall responses


@lru_cache
def get_settings() -> Settings:
    return Settings()
