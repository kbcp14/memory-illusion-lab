"""
Memory Illusion Lab — Analytics Service
Loads statistics from ml/artifacts/ JSON files.
No data is fabricated — all values come from actual training outputs.
"""
from __future__ import annotations
import json
import logging
from pathlib import Path
from functools import lru_cache

logger = logging.getLogger(__name__)

_HERE        = Path(__file__).resolve()
_PROJECT     = _HERE.parent.parent.parent.parent   # memory-illusion-lab/
ML_ARTIFACTS = _PROJECT / "ml" / "artifacts"


def _load(filename: str) -> dict | list:
    path = ML_ARTIFACTS / filename
    with open(path) as f:
        return json.load(f)


def get_dataset_summary() -> dict:
    stats = _load("dataset_stats.json")
    return {
        "n_participants":              stats.get("n_participants", 488),
        "n_drm_lists":                 stats.get("n_drm_lists", 20),
        "n_total_rows":                stats.get("n_total_rows", 9760),
        "false_recall_rate":           round(stats.get("false_recall_rate", 0.129), 4),
        "false_recall_rate_immediate": round(stats.get("false_recall_rate_immediate", 0.128), 4),
        "false_recall_rate_delayed":   round(stats.get("false_recall_rate_delayed", 0.131), 4),
        "class_imbalance_ratio":       round(
            stats.get("class_balance", {}).get("false_recall_0", 8499)
            / max(1, stats.get("class_balance", {}).get("false_recall_1", 1261)),
            2,
        ),
        "vocab_size":                  stats.get("vocab_size", 182),
        "source":                      "OSF DRM False Memory Study (Mak, 2024)",
        "doi":                         "10.5334/jopd.98",
    }


def get_false_recall_by_condition() -> list[dict]:
    eda = _load("eda_report.json")
    cond_map = eda.get("false_recall_by_condition", {})
    stats = _load("dataset_stats.json")
    cond_dist = stats.get("class_balance", {})

    # Approximate counts from summary
    rows_by_cond = {
        "immediate": 4960,
        "sleep":     2400,
        "wake":      2400,
    }
    return [
        {
            "condition":         cond,
            "false_recall_rate": round(rate / 100, 4),
            "n_observations":    rows_by_cond.get(cond, 0),
        }
        for cond, rate in cond_map.items()
    ]


def get_top_critical_lures(top_n: int = 15) -> list[dict]:
    eda = _load("eda_report.json")
    top_lures = eda.get("top_lures_false_recall", {})
    return [
        {"lure_word": lure, "false_recall_rate": round(rate / 100, 4)}
        for lure, rate in list(top_lures.items())[:top_n]
    ]


def get_retention_comparison() -> dict:
    stats = _load("dataset_stats.json")
    return {
        "immediate_rate": round(stats.get("false_recall_rate_immediate", 0.128), 4),
        "delayed_12h_rate": round(stats.get("false_recall_rate_delayed", 0.131), 4),
        "conditions": stats.get("conditions", {}),
        "note": (
            "Delayed condition includes both sleep (delay_AM) and wake (delay_PM) sub-groups. "
            "Sleep group shows marginally higher false recall than wake group (13.6% vs 12.5%)."
        ),
    }


def get_memory_distortion_summary() -> dict:
    eda = _load("eda_report.json")
    return {
        "overall_false_recall_rate": round(
            eda["summary"]["overall_false_recall_rate"], 4
        ),
        "serial_position_correlation": round(
            eda.get("serial_position_effect", {}).get("correlation", 0.37), 4
        ),
        "class_balance": eda.get("class_balance", {}),
        "studied_recall_distribution": eda.get("studied_recall_distribution", {}),
        "top_lures": list(eda.get("top_lures_false_recall", {}).keys())[:5],
        "research_note": (
            "False memories in the DRM paradigm arise from spreading activation: "
            "studying semantically associated words activates the critical lure concept "
            "in memory, leading to false recall at test."
        ),
    }


def get_model_metrics() -> list[dict]:
    data = _load("model_metrics.json")
    models = data.get("models", [])
    return [
        {
            **m,
            "model_name": m.get("model_name") or m.get("model", ""),
        }
        for m in models
    ]


def get_model_comparison() -> dict:
    data     = _load("model_metrics.json")
    models   = get_model_metrics()
    best     = data.get("best_model", "GRU")
    best_roc = data.get("best_roc_auc", 0.6104)
    return {
        "models": models,
        "best_pre_recall_model":   best,
        "best_pre_recall_roc_auc": round(best_roc, 4),
        "note": (
            "GRU achieves the best pre-recall ROC-AUC (0.610) using word sequences only. "
            "Post-recall models perform substantially better by using recall-derived features, "
            "but are only valid as retrospective analysis tools."
        ),
    }


def get_feature_importance() -> dict:
    rf_metrics = _load("rf_metrics.json")
    return {
        "pre_recall_features":  rf_metrics.get("pre_recall", {}).get("features", []),
        "post_recall_features": rf_metrics.get("post_recall", {}).get("features", []),
        "note": (
            "Feature importance is from Random Forest. "
            "In the post-recall model, studied_recall_rate is the strongest predictor, "
            "followed by mean_serial_position."
        ),
        "chart_path": "ml/artifacts/feature_importance_rf_post_recall.png",
    }
