"""
Memory Illusion Lab — Shared Data Utilities for Model Training
==============================================================

Provides feature sets for both prediction settings:

MODEL A — PRE-RECALL PREDICTION
  Uses only information available BEFORE the recall test:
  - word list identity (lure_word encoded)
  - sleep/retention condition
  - word sequence (for GRU)
  NO studied_recall_rate or any recall-derived features.

MODEL B — POST-RECALL ANALYSIS
  Adds studied_recall_rate and n_studied_recalled (derived from recall).
  Clearly labelled as post-hoc analysis, not prospective prediction.

Also provides PyTorch Dataset classes for GRU training.
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.preprocessing import LabelEncoder
from typing import Tuple, Dict, List

PROCESSED = Path(__file__).resolve().parent.parent / "data" / "processed"
ARTIFACTS = Path(__file__).resolve().parent.parent / "artifacts"

# ── Feature column definitions ────────────────────────────────────────────────

# Features available BEFORE seeing recall responses
PRE_RECALL_NUMERIC = [
    "sleep_condition_code",   # 0=immediate, 1=wake, 2=sleep
    "is_delayed",             # 0=immediate, 1=12h delay
    "list_length",            # number of studied words (mostly 8)
    "n_lure_lists",           # always 20 — constant, keeps model consistent
]

# Additional features available only AFTER recall test
POST_RECALL_EXTRA = [
    "studied_recall_rate",    # fraction of studied words recalled (recall-derived)
    "n_studied_recalled",     # count of studied words recalled (recall-derived)
    "mean_serial_position",   # mean position of recalled words (recall-derived)
]

TARGET_COL = "lure_recalled"


def load_splits(
    encode_lure: bool = True,
    encode_condition: bool = False,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """
    Load train/val/test splits and return them along with encoders.

    Returns (train_df, val_df, test_df, encoders_dict)
    Encoders are fitted on TRAIN only and applied to val/test.
    """
    train = pd.read_csv(PROCESSED / "features_train.csv")
    val   = pd.read_csv(PROCESSED / "features_val.csv")
    test  = pd.read_csv(PROCESSED / "features_test.csv")

    encoders = {}

    if encode_lure:
        le_lure = LabelEncoder()
        train["lure_word_enc"] = le_lure.fit_transform(train["lure_word"])
        val["lure_word_enc"]   = le_lure.transform(val["lure_word"])
        test["lure_word_enc"]  = le_lure.transform(test["lure_word"])
        encoders["lure_word"] = le_lure

    return train, val, test, encoders


def get_feature_matrix(
    df: pd.DataFrame,
    model: str = "pre_recall",
    include_lure_enc: bool = True,
) -> np.ndarray:
    """
    Return (X, y) numpy arrays for the given model setting.

    model='pre_recall'  → no recall-derived features (MODEL A)
    model='post_recall' → includes studied_recall_rate etc. (MODEL B)
    """
    cols = list(PRE_RECALL_NUMERIC)
    if include_lure_enc and "lure_word_enc" in df.columns:
        cols = ["lure_word_enc"] + cols
    if model == "post_recall":
        cols += [c for c in POST_RECALL_EXTRA if c in df.columns]

    X = df[cols].values.astype(np.float32)
    # Guard: replace any remaining NaN/Inf with 0 (should not occur after fix,
    # but protects inference path from unexpected missing values)
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)
    y = df[TARGET_COL].values.astype(np.int64)
    return X, y, cols


def compute_class_weight(y_train: np.ndarray) -> float:
    """
    Compute pos_weight for BCEWithLogitsLoss or class_weight for sklearn.

    Returns ratio n_negative / n_positive (weight for the positive class).
    """
    n_pos = y_train.sum()
    n_neg = len(y_train) - n_pos
    weight = n_neg / max(1, n_pos)
    return float(weight)


def load_word2idx() -> Dict[str, int]:
    with open(ARTIFACTS / "word2idx.json") as f:
        return json.load(f)


def encode_word_sequence(
    word_string: str,
    word2idx: Dict[str, int],
    max_len: int = 8,
) -> List[int]:
    """
    Convert space-separated word string to padded integer sequence.
    Unknown words → <UNK>. Shorter sequences → padded with 0 (<PAD>).
    """
    unk_idx = word2idx.get("<UNK>", word2idx.get("UNK", 0))
    words = str(word_string).strip().split()
    indices = [word2idx.get(w.lower(), unk_idx) for w in words[:max_len]]
    # Pad to max_len
    indices += [0] * (max_len - len(indices))
    return indices


def print_split_stats(
    train: pd.DataFrame, val: pd.DataFrame, test: pd.DataFrame
) -> None:
    """Print class balance and size for each split."""
    print("\n--- Split Statistics ---")
    for name, df in [("Train", train), ("Val", val), ("Test", test)]:
        n_pos = df[TARGET_COL].sum()
        n_neg = len(df) - n_pos
        rate  = n_pos / len(df)
        print(
            f"  {name:5s}: {len(df):5d} rows | "
            f"{df['participant_id'].nunique():3d} participants | "
            f"false_recall={rate:.3f} ({n_pos}/{len(df)})"
        )
    print()
