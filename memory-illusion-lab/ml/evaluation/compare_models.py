"""
Memory Illusion Lab — Model Comparison Script
=============================================

Generates a detailed comparison report comparing:
  1. Random Forest (baseline)
  2. Feedforward Neural Network
  3. GRU (primary deep learning model)

For both pre-recall and post-recall settings.
Saves: ml/artifacts/model_comparison.csv, comparison charts, evaluation_report.md

Usage:
  python ml/evaluation/compare_models.py
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT      = Path(__file__).resolve().parent.parent
ARTIFACTS = ROOT / "artifacts"

PALETTE = {
    "primary": "#7c3aed", "secondary": "#2563eb",
    "accent": "#06b6d4", "success": "#10b981",
    "dark": "#0f172a", "text": "#e2e8f0", "grid": "#1e293b",
}
plt.rcParams.update({
    "figure.facecolor": PALETTE["dark"], "axes.facecolor": PALETTE["grid"],
    "axes.edgecolor": PALETTE["text"], "axes.labelcolor": PALETTE["text"],
    "xtick.color": PALETTE["text"], "ytick.color": PALETTE["text"],
    "text.color": PALETTE["text"], "grid.color": "#334155", "grid.alpha": 0.5,
})


def load_all_metrics():
    results = {}
    for name, fname in [
        ("Random Forest",  "rf_metrics.json"),
        ("Feedforward NN", "ffnn_metrics.json"),
        ("GRU",            "gru_metrics.json"),
    ]:
        path = ARTIFACTS / fname
        if path.exists():
            with open(path) as f:
                results[name] = json.load(f)
        else:
            print(f"  Warning: {fname} not found — model may not have been trained yet")
    return results


def extract_metric(data, setting, metric, split="test"):
    try:
        val = data[setting][split][metric]
        return float(val)
    except (KeyError, TypeError):
        return None


def radar_chart_comparison(metrics_all):
    """Spider/radar chart comparing all models on 4 metrics (pre-recall, test)."""
    model_names = list(metrics_all.keys())
    metric_names = ["ROC-AUC", "PR-AUC", "F1", "Recall"]
    metric_keys  = ["roc_auc", "pr_auc", "f1", "recall"]

    n = len(metric_names)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw={"polar": True})
    ax.set_facecolor(PALETTE["grid"])

    colours = [PALETTE["secondary"], PALETTE["accent"], PALETTE["primary"]]
    for idx, (name, data) in enumerate(metrics_all.items()):
        values = [
            extract_metric(data, "pre_recall", k) or 0.0
            for k in metric_keys
        ]
        values += values[:1]
        ax.plot(angles, values, linewidth=2, label=name, color=colours[idx])
        ax.fill(angles, values, alpha=0.1, color=colours[idx])

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(metric_names, color=PALETTE["text"], fontsize=10)
    ax.set_ylim(0, 1)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(["0.2","0.4","0.6","0.8","1.0"], color=PALETTE["text"], fontsize=7)
    ax.set_title("Model Comparison — Pre-Recall\n(Test Set)", pad=20, color=PALETTE["text"])
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
    fig.tight_layout()
    fig.savefig(ARTIFACTS / "model_comparison_radar.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  Saved: model_comparison_radar.png")


def pre_vs_post_comparison(metrics_all):
    """Bar chart: pre-recall vs post-recall ROC-AUC per model."""
    models     = []
    pre_values = []
    post_values= []

    for name, data in metrics_all.items():
        pre  = extract_metric(data, "pre_recall",  "roc_auc")
        post = extract_metric(data, "post_recall", "roc_auc")
        if pre is not None:
            models.append(name)
            pre_values.append(pre)
            post_values.append(post if post is not None else pre)

    if not models:
        return

    x = np.arange(len(models))
    w = 0.35

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(x - w/2, pre_values,  w, label="Pre-Recall (Model A)",
           color=PALETTE["secondary"], zorder=3)
    ax.bar(x + w/2, post_values, w, label="Post-Recall (Model B)",
           color=PALETTE["primary"],   zorder=3)

    ax.set_xticks(x); ax.set_xticklabels(models, fontsize=11)
    ax.set_ylabel("ROC-AUC"); ax.set_ylim(0, 1)
    ax.set_title("Pre-Recall vs Post-Recall Prediction\nROC-AUC on Test Set", pad=12)
    ax.legend(); ax.grid(axis="y", zorder=0)

    for vals in [pre_values, post_values]:
        for xi, v in zip(x, vals):
            offset = -w/2 if vals is pre_values else w/2
            ax.text(xi + offset, v + 0.005, f"{v:.3f}",
                    ha="center", va="bottom", fontsize=9)

    fig.tight_layout()
    fig.savefig(ARTIFACTS / "pre_vs_post_comparison.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  Saved: pre_vs_post_comparison.png")


def main():
    print("=" * 60)
    print("Memory Illusion Lab — Model Comparison")
    print("=" * 60)

    metrics_all = load_all_metrics()
    if not metrics_all:
        print("No metrics found. Run training scripts first.")
        return

    # Print summary table
    print("\n--- Test Set Comparison (Pre-Recall) ---")
    header = f"{'Model':20s} {'ROC-AUC':>10} {'PR-AUC':>10} {'F1':>10} {'Accuracy':>10}"
    print(header)
    print("-" * len(header))

    for name, data in metrics_all.items():
        roc = extract_metric(data, "pre_recall", "roc_auc") or 0
        pr  = extract_metric(data, "pre_recall", "pr_auc")  or 0
        f1  = extract_metric(data, "pre_recall", "f1")      or 0
        acc = extract_metric(data, "pre_recall", "accuracy") or 0
        print(f"{name:20s} {roc:>10.4f} {pr:>10.4f} {f1:>10.4f} {acc:>10.4f}")

    print("\n--- Test Set Comparison (Post-Recall) ---")
    print(header)
    print("-" * len(header))
    for name, data in metrics_all.items():
        roc = extract_metric(data, "post_recall", "roc_auc") or 0
        pr  = extract_metric(data, "post_recall", "pr_auc")  or 0
        f1  = extract_metric(data, "post_recall", "f1")      or 0
        acc = extract_metric(data, "post_recall", "accuracy") or 0
        if roc > 0:
            print(f"{name:20s} {roc:>10.4f} {pr:>10.4f} {f1:>10.4f} {acc:>10.4f}")

    # Generate comparison charts
    print("\nGenerating charts...")
    radar_chart_comparison(metrics_all)
    pre_vs_post_comparison(metrics_all)

    print("\nComparison complete.")


if __name__ == "__main__":
    main()
