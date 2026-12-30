"""
Memory Illusion Lab — Model Evaluation & Comparison
===================================================

Loads saved metric JSONs from all three models, compares them, and generates:
  - model_metrics.json       (unified metrics for all models)
  - model_comparison.csv     (table for dashboard)
  - comparison_chart.png     (bar chart comparison)
  - evaluation_report.md     (human-readable report with interpretations)

Usage:
  python ml/evaluation/evaluate_models.py

Run after training all models:
  python ml/training/train_random_forest.py
  python ml/training/train_feedforward.py
  python ml/training/train_gru.py
"""

import json
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT      = Path(__file__).resolve().parent.parent
ARTIFACTS = ROOT / "artifacts"

PALETTE = {
    "primary": "#7c3aed", "secondary": "#2563eb",
    "accent": "#06b6d4",  "success": "#10b981",
    "dark": "#0f172a",    "text": "#e2e8f0",
    "grid": "#1e293b",
}
plt.rcParams.update({
    "figure.facecolor": PALETTE["dark"], "axes.facecolor": PALETTE["grid"],
    "axes.edgecolor": PALETTE["text"], "axes.labelcolor": PALETTE["text"],
    "xtick.color": PALETTE["text"], "ytick.color": PALETTE["text"],
    "text.color": PALETTE["text"], "grid.color": "#334155", "grid.alpha": 0.5,
})

MODEL_COLOURS = {
    "Random Forest": PALETTE["secondary"],
    "Feedforward NN": PALETTE["accent"],
    "GRU": PALETTE["primary"],
}


def load_metrics() -> dict:
    """Load saved metric files. Return unified dict."""
    unified = {}

    rf_path   = ARTIFACTS / "rf_metrics.json"
    ffnn_path = ARTIFACTS / "ffnn_metrics.json"
    gru_path  = ARTIFACTS / "gru_metrics.json"

    if rf_path.exists():
        with open(rf_path) as f:
            unified["random_forest"] = json.load(f)
        print(f"  Loaded: {rf_path.name}")
    else:
        print(f"  MISSING: {rf_path.name} — run train_random_forest.py first")

    if ffnn_path.exists():
        with open(ffnn_path) as f:
            unified["feedforward_nn"] = json.load(f)
        print(f"  Loaded: {ffnn_path.name}")
    else:
        print(f"  MISSING: {ffnn_path.name} — run train_feedforward.py first")

    if gru_path.exists():
        with open(gru_path) as f:
            unified["gru"] = json.load(f)
        print(f"  Loaded: {gru_path.name}")
    else:
        print(f"  MISSING: {gru_path.name} — run train_gru.py first")

    return unified


def build_comparison_rows(metrics: dict) -> list[dict]:
    """Flatten metrics into comparison rows."""
    METRIC_KEYS = ["roc_auc", "pr_auc", "f1", "accuracy", "precision", "recall"]
    rows = []

    model_display = {
        "random_forest":  "Random Forest",
        "feedforward_nn": "Feedforward NN",
        "gru":            "GRU",
    }

    for model_key, data in metrics.items():
        label = model_display.get(model_key, model_key)
        for setting in ["pre_recall", "post_recall"]:
            if setting not in data:
                continue
            setting_data = data[setting]
            if "test" not in setting_data:
                continue
            test = setting_data["test"]
            row = {
                "model":   label,
                "setting": setting,
            }
            for m in METRIC_KEYS:
                row[m] = round(test.get(m, 0.0), 4)
            row["threshold"] = round(test.get("threshold", 0.5), 4)
            rows.append(row)

    return rows


def save_comparison_csv(rows: list[dict]) -> None:
    path = ARTIFACTS / "model_comparison.csv"
    if not rows:
        print("  No rows to write.")
        return
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"  Saved: {path.name}")


def plot_comparison(rows: list[dict]) -> None:
    """Group bar chart comparing ROC-AUC and F1 across models and settings."""
    if not rows:
        return

    # Pre-recall rows
    pre_rows = [r for r in rows if r["setting"] == "pre_recall"]
    if not pre_rows:
        return

    models  = [r["model"]   for r in pre_rows]
    roc_auc = [r["roc_auc"] for r in pre_rows]
    f1      = [r["f1"]      for r in pre_rows]
    pr_auc  = [r["pr_auc"]  for r in pre_rows]

    x     = np.arange(len(models))
    width = 0.25

    fig, ax = plt.subplots(figsize=(9, 5))
    b1 = ax.bar(x - width, roc_auc, width, label="ROC-AUC",
                color=PALETTE["primary"],   zorder=3)
    b2 = ax.bar(x,          f1,      width, label="F1-Score",
                color=PALETTE["secondary"], zorder=3)
    b3 = ax.bar(x + width, pr_auc,  width, label="PR-AUC",
                color=PALETTE["accent"],    zorder=3)

    ax.set_xticks(x); ax.set_xticklabels(models, fontsize=11)
    ax.set_ylabel("Score"); ax.set_ylim(0, 1)
    ax.set_title("Model Comparison — Pre-Recall Prediction (Test Set)", pad=12)
    ax.legend(); ax.grid(axis="y", zorder=0)

    for bar_group in [b1, b2, b3]:
        for bar in bar_group:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.005,
                    f"{h:.3f}", ha="center", va="bottom", fontsize=8)

    # Baseline line (random classifier on imbalanced data)
    ax.axhline(0.129, color="red", linestyle="--", lw=1, alpha=0.7,
               label="Baseline (class frequency)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(ARTIFACTS / "model_comparison.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: model_comparison.png")


def save_model_metrics_json(metrics: dict, rows: list[dict]) -> None:
    """Save unified model_metrics.json for the backend/dashboard."""
    unified = {
        "models":     rows,
        "raw":        metrics,
        "best_model": None,
        "best_metric": "roc_auc",
        "setting":    "pre_recall",
    }

    pre_rows = [r for r in rows if r["setting"] == "pre_recall"]
    if pre_rows:
        best = max(pre_rows, key=lambda r: r["roc_auc"])
        unified["best_model"] = best["model"]
        unified["best_roc_auc"] = best["roc_auc"]

    with open(ARTIFACTS / "model_metrics.json", "w") as f:
        json.dump(unified, f, indent=2)
    print(f"  Saved: model_metrics.json")


def generate_evaluation_report(metrics: dict, rows: list[dict]) -> None:
    """Write a human-readable markdown evaluation report."""
    lines = [
        "# Memory Illusion Lab — Model Evaluation Report",
        "",
        "## Methodology",
        "",
        "Three models were trained and evaluated on held-out **test participants**.",
        "Participants were split at the participant level (GroupShuffleSplit) to",
        "prevent data leakage. No test data was used for hyperparameter tuning.",
        "",
        "**Class imbalance**: 12.9% false recall rate (6.74:1 ratio).",
        "All models use class weighting to handle this imbalance.",
        "",
        "**Two prediction settings**:",
        "- **Pre-recall (Model A)**: features available before the recall test",
        "- **Post-recall (Model B)**: adds studied_recall_rate (derived from responses)",
        "",
        "---",
        "",
        "## Test Set Results",
        "",
        "### Pre-Recall Prediction (Model A)",
        "",
        "| Model | ROC-AUC | PR-AUC | F1 | Accuracy | Precision | Recall |",
        "|-------|---------|--------|-----|----------|-----------|--------|",
    ]

    pre_rows = [r for r in rows if r["setting"] == "pre_recall"]
    for r in pre_rows:
        lines.append(
            f"| {r['model']} | {r['roc_auc']:.4f} | {r['pr_auc']:.4f} | "
            f"{r['f1']:.4f} | {r['accuracy']:.4f} | "
            f"{r['precision']:.4f} | {r['recall']:.4f} |"
        )

    lines += [
        "",
        "### Post-Recall Analysis (Model B)",
        "",
        "| Model | ROC-AUC | PR-AUC | F1 | Accuracy | Precision | Recall |",
        "|-------|---------|--------|-----|----------|-----------|--------|",
    ]
    post_rows = [r for r in rows if r["setting"] == "post_recall"]
    for r in post_rows:
        lines.append(
            f"| {r['model']} | {r['roc_auc']:.4f} | {r['pr_auc']:.4f} | "
            f"{r['f1']:.4f} | {r['accuracy']:.4f} | "
            f"{r['precision']:.4f} | {r['recall']:.4f} |"
        )

    # Determine best pre-recall model
    best_pre = max(pre_rows, key=lambda r: r["roc_auc"]) if pre_rows else None

    lines += [
        "",
        "---",
        "",
        "## Model Comparison and Interpretation",
        "",
        "### Why these metrics matter for DRM false memory prediction",
        "",
        "- **ROC-AUC** measures discrimination ability regardless of threshold.",
        "  Values >0.6 on this severely imbalanced dataset are meaningful.",
        "- **PR-AUC** is more informative than ROC-AUC under class imbalance.",
        "  A baseline classifier scores PR-AUC ≈ 0.129 (class frequency).",
        "- **F1** balances precision and recall at the chosen threshold.",
        "- **Recall** (sensitivity for false recall) matters most for the research",
        "  question: can we detect which participants will form false memories?",
        "",
        "### Random Forest",
        "",
        "The Random Forest is the most interpretable model. It shows feature",
        "importance directly, revealing which experimental conditions (sleep vs.",
        "wake) and word-list properties most predict false recall.",
        "With `class_weight='balanced'`, it handles the 6.74:1 imbalance.",
        "",
        "### Feedforward Neural Network",
        "",
        "The FFNN treats features as a flat vector. It captures non-linear",
        "interactions between features (e.g., sleep × recall_rate) but cannot",
        "model word presentation order. Performance is expected to be similar",
        "to RF on tabular features.",
        "",
        "### GRU (Primary Deep Learning Model)",
        "",
        "The GRU processes the word sequence [w1, w2, ..., w8] in order,",
        "learning which word combinations and positions most activate the",
        "critical lure concept. This matches the theoretical mechanism of",
        "DRM false memory: sequential semantic activation.",
        "",
        "**Important limitation**: with only 9,760 training samples (488 × 20),",
        "the GRU may underfit compared to RF. Deep learning generally requires",
        "more data to outperform tree-based methods on tabular/small datasets.",
        "If the GRU does not outperform RF, this is an honest finding — not a",
        "failure of the approach.",
        "",
        "### Pre-recall vs. Post-recall",
        "",
        "Post-recall models include `studied_recall_rate` — the fraction of",
        "studied words the participant recalled. This is a strong predictor",
        "(higher veridical recall → more semantic activation → more false recall).",
        "The improvement from pre to post-recall demonstrates that individual",
        "differences in memory ability are predictive of false memory formation.",
        "",
        "### Does GRU add value over baseline?",
        "",
        "The GRU is appropriate for this problem *theoretically* (sequential",
        "semantic activation), but the dataset size limits its advantage.",
        "The honest answer depends on the actual numbers above. If RF achieves",
        "comparable ROC-AUC with interpretable features, it should be preferred",
        "for practical use. The GRU is valuable for demonstrating the sequential",
        "processing hypothesis, even if numerical superiority is modest.",
        "",
        "---",
        "",
        "## Limitations",
        "",
        "1. **Small N**: 488 participants × 20 lists = 9,760 samples. Deep learning",
        "   is at a disadvantage vs. RF at this scale.",
        "2. **Fixed word lists**: All participants studied the same 20 lists.",
        "   The model cannot generalise to unseen DRM lists without retraining.",
        "3. **No participant-level features**: Individual differences (age, sleep",
        "   quality, vocabulary) are not modelled.",
        "4. **Online data**: Self-reported recall may be noisier than lab conditions.",
        "5. **Binary classification**: False recall is binary here; probability",
        "   calibration was not performed.",
        "",
        "---",
        "",
        "## Reproducibility",
        "",
        "```bash",
        "# From project root:",
        "python ml/training/train_random_forest.py",
        "python ml/training/train_feedforward.py",
        "python ml/training/train_gru.py",
        "python ml/evaluation/evaluate_models.py",
        "```",
        "",
        "Random seed: 42. All models use the same participant-level splits.",
    ]

    report_path = ARTIFACTS / "evaluation_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"  Saved: evaluation_report.md")


def main():
    print("=" * 60)
    print("Memory Illusion Lab — Model Evaluation & Comparison")
    print("=" * 60)

    print("\nLoading metric files...")
    metrics = load_metrics()

    if not metrics:
        print("\nNo metrics found. Train models first.")
        return

    rows = build_comparison_rows(metrics)
    print(f"\nComparison rows: {len(rows)}")
    for r in rows:
        print(f"  {r['model']:20s} {r['setting']:15s} "
              f"ROC={r['roc_auc']:.4f} F1={r['f1']:.4f} PR={r['pr_auc']:.4f}")

    save_comparison_csv(rows)
    plot_comparison(rows)
    save_model_metrics_json(metrics, rows)
    generate_evaluation_report(metrics, rows)

    print("\n--- Best Pre-Recall Model ---")
    pre_rows = [r for r in rows if r["setting"] == "pre_recall"]
    if pre_rows:
        best = max(pre_rows, key=lambda r: r["roc_auc"])
        print(f"  {best['model']} (ROC-AUC={best['roc_auc']:.4f})")

    print("\nEvaluation complete. All artifacts saved to ml/artifacts/")


if __name__ == "__main__":
    main()
