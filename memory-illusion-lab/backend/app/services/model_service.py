"""
Memory Illusion Lab — Model Inference Service
==============================================

Loads ALL trained models once at startup and exposes inference functions.
Models are NEVER retrained here. Preprocessing exactly mirrors training-time
transformations in ml/training/data_utils.py.

Pre-recall  → GRU (primary) + Random Forest
Post-recall → Random Forest (post_recall model)
"""
from __future__ import annotations

import json
import logging
import pickle
import sys
from pathlib import Path
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)

# ── Resolve paths ─────────────────────────────────────────────────────────────
_HERE        = Path(__file__).resolve()
_PROJECT     = _HERE.parent.parent.parent.parent   # memory-illusion-lab/
ML_ARTIFACTS = _PROJECT / "ml" / "artifacts"
ML_TRAINING  = _PROJECT / "ml" / "training"

# Add ml/training to path so we can import model classes
if str(ML_TRAINING) not in sys.path:
    sys.path.insert(0, str(ML_TRAINING))

# ── Constants from training ───────────────────────────────────────────────────
MAX_SEQ      = 8      # DRM list length (matches training)
EMBED_DIM    = 50
HIDDEN_DIM   = 64
N_LAYERS     = 2
DROPOUT      = 0.3

# Thresholds tuned on validation set during Phase 2
GRU_THRESHOLD        = 0.5031
RF_PRE_THRESHOLD     = 0.4677
RF_POST_THRESHOLD    = 0.5714
FFNN_PRE_THRESHOLD   = 0.5

MODEL_VERSION = "2.0"


# ── Model cache ───────────────────────────────────────────────────────────────
_cache: dict[str, Any] = {}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _load_word2idx() -> dict[str, int]:
    if "word2idx" not in _cache:
        path = ML_ARTIFACTS / "word2idx.json"
        with open(path) as f:
            _cache["word2idx"] = json.load(f)
        logger.info("Loaded word2idx (%d tokens)", len(_cache["word2idx"]))
    return _cache["word2idx"]


def _load_drm_wordlists() -> dict[str, list[str]]:
    if "drm_wordlists" not in _cache:
        with open(ML_ARTIFACTS / "drm_wordlists.json") as f:
            _cache["drm_wordlists"] = json.load(f)
    return _cache["drm_wordlists"]


def _load_dataset_stats() -> dict:
    if "dataset_stats" not in _cache:
        with open(ML_ARTIFACTS / "dataset_stats.json") as f:
            _cache["dataset_stats"] = json.load(f)
    return _cache["dataset_stats"]


def _load_model_metrics() -> dict:
    if "model_metrics" not in _cache:
        with open(ML_ARTIFACTS / "model_metrics.json") as f:
            _cache["model_metrics"] = json.load(f)
    return _cache["model_metrics"]


def _load_eda_report() -> dict:
    if "eda_report" not in _cache:
        with open(ML_ARTIFACTS / "eda_report.json") as f:
            _cache["eda_report"] = json.load(f)
    return _cache["eda_report"]


def _encode_sequence(word_string: str, word2idx: dict[str, int]) -> list[int]:
    """Mirror of data_utils.encode_word_sequence used at training time."""
    unk = word2idx.get("<UNK>", 0)
    words = str(word_string).strip().lower().split()
    indices = [word2idx.get(w, unk) for w in words[:MAX_SEQ]]
    indices += [0] * (MAX_SEQ - len(indices))   # PAD = 0
    return indices


def _condition_to_code(sleep_condition: str) -> int:
    return {"immediate": 0, "wake": 1, "sleep": 2}.get(sleep_condition.lower(), 0)


# ── GRU loader ────────────────────────────────────────────────────────────────

def _load_gru():
    if "gru" not in _cache:
        import torch
        from train_gru import GRUFalseMemoryModel   # from ml/training/

        ckpt_path = ML_ARTIFACTS / "gru_pre_recall.pt"
        if not ckpt_path.exists():
            raise FileNotFoundError(f"GRU checkpoint not found: {ckpt_path}")

        ckpt  = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        model = GRUFalseMemoryModel(
            vocab_size  = ckpt["vocab_size"],
            embed_dim   = ckpt["embed_dim"],
            hidden_dim  = ckpt["hidden_dim"],
            n_layers    = ckpt["n_layers"],
            dropout     = ckpt["dropout"],
        )
        model.load_state_dict(ckpt["state_dict"])
        model.eval()
        _cache["gru"] = model
        _cache["gru_meta"] = ckpt
        logger.info("GRU loaded (%d params, glove=%s)",
                    ckpt.get("n_params", 0), ckpt.get("glove_used", False))
    return _cache["gru"]


# ── RF loader ─────────────────────────────────────────────────────────────────

def _load_rf(setting: str):
    key = f"rf_{setting}"
    if key not in _cache:
        path = ML_ARTIFACTS / f"random_forest_{setting}.pkl"
        if not path.exists():
            raise FileNotFoundError(f"RF model not found: {path}")
        with open(path, "rb") as f:
            _cache[key] = pickle.load(f)
        logger.info("Random Forest (%s) loaded", setting)
    return _cache[key]


# ── Startup preload ───────────────────────────────────────────────────────────

def preload_all_models() -> dict[str, bool]:
    """Load every model during app startup. Returns status dict."""
    status: dict[str, bool] = {}
    for name, loader in [
        ("gru",           _load_gru),
        ("rf_pre_recall", lambda: _load_rf("pre_recall")),
        ("rf_post_recall",lambda: _load_rf("post_recall")),
        ("word2idx",      _load_word2idx),
        ("drm_wordlists", _load_drm_wordlists),
        ("dataset_stats", _load_dataset_stats),
        ("model_metrics", _load_model_metrics),
        ("eda_report",    _load_eda_report),
    ]:
        try:
            loader()
            status[name] = True
        except Exception as exc:
            logger.error("Failed to load %s: %s", name, exc)
            status[name] = False
    return status


# ── Public inference API ──────────────────────────────────────────────────────

def predict_pre_recall_gru(
    studied_words:   str,
    sleep_condition: str,
    is_delayed:      int,
) -> dict:
    """
    GRU pre-recall prediction.
    Input must match training features exactly.
    Returns actual model probability — no hardcoding.
    """
    import torch

    model    = _load_gru()
    word2idx = _load_word2idx()

    seq     = _encode_sequence(studied_words, word2idx)
    cond    = [float(_condition_to_code(sleep_condition)), float(is_delayed)]

    seq_t  = torch.tensor([seq],  dtype=torch.long)
    cond_t = torch.tensor([cond], dtype=torch.float32)

    with torch.inference_mode():
        logit = model(seq_t, cond_t)
        prob  = float(torch.sigmoid(logit).item())

    pred = int(prob >= GRU_THRESHOLD)
    return {
        "model_name":            "gru",
        "prediction_type":       "pre_recall",
        "predicted_probability": round(prob, 6),
        "classification":        pred,
        "threshold_used":        GRU_THRESHOLD,
        "model_version":         MODEL_VERSION,
        "disclaimer":            (
            "This is an experimental ML estimate based on trained patterns from "
            "488 research participants. It is NOT a psychological assessment or diagnosis."
        ),
    }


def predict_pre_recall_rf(
    lure_word_enc:        int,
    sleep_condition_code: int,
    is_delayed:           int,
    list_length:          float = 8.0,
    n_lure_lists:         float = 20.0,
) -> dict:
    """Random Forest pre-recall prediction."""
    model = _load_rf("pre_recall")
    X = np.array(
        [[lure_word_enc, sleep_condition_code, is_delayed, list_length, n_lure_lists]],
        dtype=np.float32,
    )
    X = np.nan_to_num(X, nan=0.0)
    prob = float(model.predict_proba(X)[0, 1])
    pred = int(prob >= RF_PRE_THRESHOLD)
    return {
        "model_name":            "random_forest",
        "prediction_type":       "pre_recall",
        "predicted_probability": round(prob, 6),
        "classification":        pred,
        "threshold_used":        RF_PRE_THRESHOLD,
        "model_version":         MODEL_VERSION,
        "disclaimer":            (
            "Random Forest pre-recall estimate. "
            "Not a psychological assessment or diagnosis."
        ),
    }


def predict_post_recall_rf(
    lure_word_enc:        int,
    sleep_condition_code: int,
    is_delayed:           int,
    studied_recall_rate:  float,
    n_studied_recalled:   float,
    mean_serial_position: float,
    list_length:          float = 8.0,
    n_lure_lists:         float = 20.0,
) -> dict:
    """
    Random Forest post-recall analysis.
    Uses recall-derived features — clearly labelled as retrospective analysis.
    """
    model = _load_rf("post_recall")
    X = np.array([[
        lure_word_enc, sleep_condition_code, is_delayed,
        list_length, n_lure_lists,
        studied_recall_rate, n_studied_recalled, mean_serial_position,
    ]], dtype=np.float32)
    X = np.nan_to_num(X, nan=0.0)
    prob = float(model.predict_proba(X)[0, 1])
    pred = int(prob >= RF_POST_THRESHOLD)
    return {
        "model_name":            "random_forest",
        "prediction_type":       "post_recall",
        "predicted_probability": round(prob, 6),
        "classification":        pred,
        "threshold_used":        RF_POST_THRESHOLD,
        "model_version":         MODEL_VERSION,
        "disclaimer":            (
            "POST-RECALL RETROSPECTIVE ANALYSIS only. "
            "Uses recall-derived features unavailable before the memory test. "
            "This is not a prospective prediction."
        ),
    }


def get_lure_word_encoding(lure_word: str) -> int:
    """
    Return the label-encoded integer for a lure word.
    Matches the LabelEncoder fitted on train set during Phase 2.
    Unknown lures → 0 (safe fallback).
    """
    # We reconstruct from the known sorted list of 20 lure words
    known_lures = sorted([
        "anger", "chair", "city", "cold", "doctor",
        "mountain", "needle", "river", "rough", "sleep",
        "smell", "smoke", "soft", "sweet", "window",
        # remaining 5 from dataset
        "spider", "foot", "alarm", "cigarette", "trash",
    ])
    lure_lower = lure_word.strip().lower()
    # Build an index matching LabelEncoder.fit(sorted(unique_lure_words))
    drm = _load_drm_wordlists()
    all_lures = sorted(drm.keys())
    try:
        return all_lures.index(lure_lower)
    except ValueError:
        logger.warning("Unknown lure word: %s — encoding as 0", lure_word)
        return 0


def get_studied_words_for_lure(lure_word: str) -> str | None:
    """Return space-joined studied words for a known lure word."""
    drm = _load_drm_wordlists()
    words = drm.get(lure_word.strip().lower())
    return " ".join(words) if words else None
