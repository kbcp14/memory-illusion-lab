"""
Memory Illusion Lab — Random Forest Baseline
=============================================

Trains two RF classifiers:
  - Model A: pre-recall prediction (no recall-derived features)
  - Model B: post-recall analysis (adds studied_recall_rate etc.)

Key design decisions:
  - class_weight='balanced' handles 6.74:1 imbalance automatically
  - Hyperparameter search on TRAIN+VAL only (threshold also from val)
  - Threshold tuned on val set for best F1 (not defaulting to 0.5)
  - Feature importance chart saved for model explainability

Usage:
  python ml/training/train_random_forest.py
"""

import json
import pickle
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    f1_score, precision_recall_curve, roc_auc_score, roc_curve,
    average_precision_score,
)
from sklearn.model_selection import cross_val_score

# Project paths
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "training"))
from data_utils import (
    load_splits, get_feature_matrix, compute_class_weight, print_split_stats,
    PRE_RECALL_NUMERIC, POST_RECALL_EXTRA,
)

ARTIFACTS = ROOT / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)

RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

PALETTE = {
    "primary": "#7c3aed", "secondary": "#2563eb",
    "accent": "#06b6d4", "dark": "#0f172a",
    "text": "#e2e8f0", "grid": "#1e293b",
}
plt.rcParams.update({
    "figure.facecolor": PALETTE["dark"], "axes.facecolor": PALETTE["grid"],
    "axes.edgecolor": PALETTE["text"], "axes.labelcolor": PALETTE["text"],
    "xtick.color": PALETTE["text"], "ytick.color": PALETTE["text"],
    "text.color": PALETTE["text"], "grid.color": "#334155", "grid.alpha": 0.5,
})


# ── Threshold tuning ──────────────────────────────────────────────────────────

def tune_threshold(y_true: np.ndarray, y_prob: np.ndarray) -> float:
    """Find threshold maximising F1 on validation data."""
    precisions, recalls, thresholds = precision_recall_curve(y_true, y_prob)
    f1_scores = 2 * precisions * recalls / np.maximum(precisions + recalls, 1e-9)
    best_idx = np.argmax(f1_scores[:-1])
    best_thr = float(thresholds[best_idx])
    print(f"  Best threshold (val F1): {best_thr:.4f} → F1={f1_scores[best_idx]:.4f}")
    return best_thr


# ── Evaluation ────────────────────────────────────────────────────────────────

def evaluate(
    model: RandomForestClassifier,
    X: np.ndarray,
    y: np.ndarray,
    threshold: float,
    name: str,
    feature_names: list,
    model_tag: str,
) -> dict:
    y_prob = model.predict_proba(X)[:, 1]
    y_pred = (y_prob >= threshold).astype(int)

    acc  = accuracy_score(y, y_pred)
    roc  = roc_auc_score(y, y_prob)
    pr   = average_precision_score(y, y_prob)
    f1   = f1_score(y, y_pred, zero_division=0)
    report = classification_report(y, y_pred, output_dict=True, zero_division=0)
    cm   = confusion_matrix(y, y_pred)

    print(f"\n--- {name} Evaluation ({model_tag}) ---")
    print(f"  Accuracy:  {acc:.4f}")
    print(f"  ROC-AUC:   {roc:.4f}")
    print(f"  PR-AUC:    {pr:.4f}")
    print(f"  F1:        {f1:.4f}")
    print(f"  Confusion matrix:\n{cm}")

    # Confusion matrix chart
    fig, ax = plt.subplots(figsize=(4, 4))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.set_xticklabels(["Pred 0", "Pred 1"])
    ax.set_yticklabels(["True 0", "True 1"])
    for i in range(2):
        for j in range(2):
            ax.text(j, i, cm[i, j], ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else PALETTE["text"],
                    fontsize=14, fontweight="bold")
    ax.set_title(f"Confusion Matrix\n{model_tag} ({name})", pad=8)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / f"confusion_matrix_rf_{model_tag}_{name.lower()}.png",
                dpi=150, bbox_inches="tight")
    plt.close(fig)

    # ROC curve
    fpr, tpr, _ = roc_curve(y, y_prob)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot(fpr, tpr, color=PALETTE["primary"], lw=2,
            label=f"ROC-AUC = {roc:.3f}")
    ax.plot([0, 1], [0, 1], "k--", lw=1, alpha=0.5)
    ax.set_xlabel("False Positive Rate"); ax.set_ylabel("True Positive Rate")
    ax.set_title(f"ROC Curve — RF {model_tag} ({name})", pad=8)
    ax.legend(); ax.grid(True)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / f"roc_curve_rf_{model_tag}_{name.lower()}.png",
                dpi=150, bbox_inches="tight")
    plt.close(fig)

    # Precision-Recall curve
    precision, recall, _ = precision_recall_curve(y, y_prob)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot(recall, precision, color=PALETTE["accent"], lw=2,
            label=f"PR-AUC = {pr:.3f}")
    ax.axhline(y.mean(), color="gray", linestyle="--", lw=1,
               label=f"Baseline = {y.mean():.3f}")
    ax.set_xlabel("Recall"); ax.set_ylabel("Precision")
    ax.set_title(f"Precision-Recall — RF {model_tag} ({name})", pad=8)
    ax.legend(); ax.grid(True)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / f"precision_recall_rf_{model_tag}_{name.lower()}.png",
                dpi=150, bbox_inches="tight")
    plt.close(fig)

    pos_rep = report.get("1", report.get(1, {"precision": 0.0, "recall": 0.0}))
    return {
        "accuracy": float(acc),
        "roc_auc": float(roc),
        "pr_auc": float(pr),
        "f1": float(f1),
        "precision": float(pos_rep.get("precision", 0.0)),
        "recall": float(pos_rep.get("recall", 0.0)),
        "threshold": float(threshold),
        "confusion_matrix": cm.tolist(),
        "n_samples": int(len(y)),
        "n_positive": int(y.sum()),
    }


# ── Feature importance ────────────────────────────────────────────────────────

def plot_feature_importance(
    model: RandomForestClassifier,
    feature_names: list,
    model_tag: str,
) -> None:
    importances = model.feature_importances_
    idx = np.argsort(importances)[::-1]
    sorted_names = [feature_names[i] for i in idx]
    sorted_imp   = importances[idx]

    fig, ax = plt.subplots(figsize=(8, max(3, len(feature_names) * 0.5)))
    ax.barh(sorted_names[::-1], sorted_imp[::-1],
            color=PALETTE["primary"], zorder=3)
    ax.set_xlabel("Feature Importance (Gini)")
    ax.set_title(f"Random Forest Feature Importance ({model_tag})", pad=8)
    ax.grid(axis="x", zorder=0)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / f"feature_importance_rf_{model_tag}.png",
                dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Feature importance chart saved.")


# ── Train + evaluate one setting ──────────────────────────────────────────────

def train_and_evaluate(
    train: "pd.DataFrame",
    val:   "pd.DataFrame",
    test:  "pd.DataFrame",
    model_tag: str,     # 'pre_recall' or 'post_recall'
) -> dict:

    X_tr, y_tr, feat_names = get_feature_matrix(train, model=model_tag)
    X_va, y_va, _          = get_feature_matrix(val,   model=model_tag)
    X_te, y_te, _          = get_feature_matrix(test,  model=model_tag)

    print(f"\n{'='*60}")
    print(f"Random Forest — {model_tag.upper()}")
    print(f"Features ({len(feat_names)}): {feat_names}")
    print(f"Train pos_weight: {compute_class_weight(y_tr):.2f}")
    print(f"{'='*60}")

    # Hyperparameter grid — tuned on val F1
    best_val_f1   = -1.0
    best_model    = None
    best_params   = {}

    param_grid = [
        {"n_estimators": n, "max_depth": d, "min_samples_leaf": m}
        for n in [200, 400]
        for d in [None, 10, 20]
        for m in [1, 5]
    ]

    for params in param_grid:
        rf = RandomForestClassifier(
            class_weight="balanced",
            random_state=RANDOM_STATE,
            n_jobs=-1,
            **params,
        )
        rf.fit(X_tr, y_tr)
        y_prob_va = rf.predict_proba(X_va)[:, 1]
        thr = tune_threshold(y_va, y_prob_va)
        f1  = f1_score(y_va, (y_prob_va >= thr).astype(int), zero_division=0)
        if f1 > best_val_f1:
            best_val_f1 = f1
            best_model  = rf
            best_params = {**params, "threshold": thr}

    print(f"\nBest params: {best_params} | Val F1: {best_val_f1:.4f}")
    threshold = best_params["threshold"]

    # Save model
    out_path = ARTIFACTS / f"random_forest_{model_tag}.pkl"
    with open(out_path, "wb") as fh:
        pickle.dump(best_model, fh)
    print(f"Model saved: {out_path}")

    # Feature importance
    plot_feature_importance(best_model, feat_names, model_tag)

    # Evaluate on val and test
    val_metrics  = evaluate(best_model, X_va, y_va, threshold,
                            "Val",  feat_names, model_tag)
    test_metrics = evaluate(best_model, X_te, y_te, threshold,
                            "Test", feat_names, model_tag)

    return {
        "model":        "random_forest",
        "setting":      model_tag,
        "best_params":  best_params,
        "features":     feat_names,
        "val":          val_metrics,
        "test":         test_metrics,
    }


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    import pandas as pd  # local import keeps top-level light

    print("Loading data...")
    train, val, test, encoders = load_splits(encode_lure=True)
    print_split_stats(train, val, test)

    t0 = time.time()
    results_pre  = train_and_evaluate(train, val, test, "pre_recall")
    results_post = train_and_evaluate(train, val, test, "post_recall")
    elapsed = time.time() - t0

    # Save combined metrics
    all_results = {
        "model":        "random_forest",
        "training_time_seconds": elapsed,
        "pre_recall":   results_pre,
        "post_recall":  results_post,
    }
    with open(ARTIFACTS / "rf_metrics.json", "w") as f:
        json.dump(all_results, f, indent=2)

    print(f"\n{'='*60}")
    print("RANDOM FOREST SUMMARY")
    print(f"{'='*60}")
    for tag, res in [("PRE-RECALL", results_pre), ("POST-RECALL", results_post)]:
        print(f"\n  {tag}:")
        print(f"    Test ROC-AUC : {res['test']['roc_auc']:.4f}")
        print(f"    Test PR-AUC  : {res['test']['pr_auc']:.4f}")
        print(f"    Test F1      : {res['test']['f1']:.4f}")
        print(f"    Test Accuracy: {res['test']['accuracy']:.4f}")
    print(f"\n  Training time: {elapsed:.1f}s")
    print(f"  Results saved to: {ARTIFACTS}/rf_metrics.json")


if __name__ == "__main__":
    main()
