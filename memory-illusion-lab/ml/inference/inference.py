"""
Memory Illusion Lab — Inference Pipeline
========================================

Loads the best trained model and provides a predict() function
used by the FastAPI backend to serve predictions.

Loads models lazily (once on first call) to avoid startup delays.
"""

import json
import pickle
from pathlib import Path
from typing import Optional

import numpy as np
import torch
import torch.nn as nn

ROOT      = Path(__file__).resolve().parent.parent
ARTIFACTS = ROOT / "artifacts"

# ── Lazy model cache ──────────────────────────────────────────────────────────
_models   = {}
_word2idx: Optional[dict] = None
_config:   Optional[dict] = None


def _get_word2idx() -> dict:
    global _word2idx
    if _word2idx is None:
        with open(ARTIFACTS / "word2idx.json") as f:
            _word2idx = json.load(f)
    return _word2idx


def _get_config() -> dict:
    global _config
    if _config is None:
        with open(ARTIFACTS / "model_config.json") as f:
            _config = json.load(f)
    return _config


def _load_rf(setting: str = "pre_recall"):
    key = f"rf_{setting}"
    if key not in _models:
        path = ARTIFACTS / f"random_forest_{setting}.pkl"
        if not path.exists():
            raise FileNotFoundError(f"Model not found: {path}")
        with open(path, "rb") as f:
            _models[key] = pickle.load(f)
    return _models[key]


def _load_gru() -> nn.Module:
    if "gru" not in _models:
        path = ARTIFACTS / "gru_pre_recall.pt"
        if not path.exists():
            raise FileNotFoundError(f"GRU checkpoint not found: {path}")

        # Import model class — inline to avoid circular imports
        import sys
        sys.path.insert(0, str(ROOT / "training"))
        from train_gru import GRUFalseMemoryModel

        ckpt  = torch.load(path, map_location="cpu", weights_only=False)
        model = GRUFalseMemoryModel(
            vocab_size  = ckpt["vocab_size"],
            embed_dim   = ckpt["embed_dim"],
            hidden_dim  = ckpt["hidden_dim"],
            n_layers    = ckpt["n_layers"],
            dropout     = ckpt["dropout"],
        )
        model.load_state_dict(ckpt["state_dict"])
        model.eval()
        _models["gru"] = model
    return _models["gru"]


def _encode_sequence(word_string: str, max_len: int = 8) -> list[int]:
    word2idx = _get_word2idx()
    unk = word2idx.get("<UNK>", 0)
    words = str(word_string).strip().lower().split()
    indices = [word2idx.get(w, unk) for w in words[:max_len]]
    indices += [0] * (max_len - len(indices))
    return indices


def _pre_recall_features(
    lure_word: str,
    sleep_condition_code: int,  # 0=immediate, 1=wake, 2=sleep
    is_delayed: int,            # 0 or 1
    list_length: int = 8,
    n_lure_lists: int = 20,
    lure_encoder=None,
) -> np.ndarray:
    """Build the pre-recall feature vector in the correct column order."""
    lure_enc = 0
    if lure_encoder is not None:
        try:
            lure_enc = int(lure_encoder.transform([lure_word])[0])
        except Exception:
            lure_enc = 0

    return np.array(
        [lure_enc, sleep_condition_code, is_delayed, list_length, n_lure_lists],
        dtype=np.float32,
    ).reshape(1, -1)


# ── Public API ─────────────────────────────────────────────────────────────────

def predict_false_recall_rf(
    lure_word: str,
    sleep_condition: str,       # "immediate" | "wake" | "sleep"
    is_delayed: int,
    studied_recall_rate: float = 0.0,
    n_studied_recalled: float  = 0.0,
    mean_serial_position: float = 66.5,
    setting: str = "pre_recall",
) -> dict:
    """
    Predict probability of false recall using the Random Forest model.
    Returns a dict with 'probability', 'prediction' (0/1), and 'model'.
    """
    cond_map = {"immediate": 0, "wake": 1, "sleep": 2}
    cond_code = cond_map.get(sleep_condition, 0)

    model = _load_rf(setting)
    config = _get_config()

    if setting == "pre_recall":
        X = np.array(
            [0, cond_code, is_delayed, 8, 20],
            dtype=np.float32,
        ).reshape(1, -1)
    else:
        X = np.array(
            [0, cond_code, is_delayed, 8, 20,
             studied_recall_rate, n_studied_recalled, mean_serial_position],
            dtype=np.float32,
        ).reshape(1, -1)

    prob = float(model.predict_proba(X)[0, 1])
    pred = int(model.predict(X)[0])
    return {
        "model":       "random_forest",
        "setting":     setting,
        "probability": round(prob, 4),
        "prediction":  pred,
    }


def predict_false_recall_gru(
    studied_words: str,         # space-separated list of studied words
    sleep_condition: str = "immediate",
    is_delayed: int = 0,
) -> dict:
    """
    Predict probability of false recall using the GRU model.
    Takes the word sequence as input.
    """
    cond_map = {"immediate": 0, "wake": 1, "sleep": 2}
    cond_code = cond_map.get(sleep_condition, 0)

    model   = _load_gru()
    seq     = _encode_sequence(studied_words)
    seq_t   = torch.tensor([seq],      dtype=torch.long)
    cond_t  = torch.tensor([[cond_code, is_delayed]], dtype=torch.float32)

    with torch.no_grad():
        logit = model(seq_t, cond_t)
        prob  = float(torch.sigmoid(logit).item())

    pred = int(prob >= 0.5)
    return {
        "model":       "gru",
        "setting":     "pre_recall",
        "probability": round(prob, 4),
        "prediction":  pred,
        "sequence":    studied_words,
    }


def get_all_model_metrics() -> dict:
    """Return cached metrics for the dashboard."""
    path = ARTIFACTS / "model_metrics.json"
    if not path.exists():
        return {}
    with open(path) as f:
        return json.load(f)


def get_dataset_stats() -> dict:
    path = ARTIFACTS / "dataset_stats.json"
    if not path.exists():
        return {}
    with open(path) as f:
        return json.load(f)
