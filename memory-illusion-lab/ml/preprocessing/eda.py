"""
Memory Illusion Lab — Exploratory Data Analysis
================================================

Generates summary statistics and charts from the processed DRM dataset.
Run after preprocessing: python ml/preprocessing/eda.py

Saves:
  - ml/artifacts/eda_report.json  (all statistics as JSON for the dashboard)
  - ml/artifacts/eda_*.png        (charts)
"""

import json
import logging
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

# --- Colour palette (matches the dark navy/purple frontend) ---
PALETTE = {
    "primary": "#7c3aed",
    "secondary": "#2563eb",
    "accent": "#06b6d4",
    "dark": "#0f172a",
    "text": "#e2e8f0",
    "grid": "#1e293b",
}
plt.rcParams.update({
    "figure.facecolor": PALETTE["dark"],
    "axes.facecolor": PALETTE["grid"],
    "axes.edgecolor": PALETTE["text"],
    "axes.labelcolor": PALETTE["text"],
    "xtick.color": PALETTE["text"],
    "ytick.color": PALETTE["text"],
    "text.color": PALETTE["text"],
    "grid.color": "#334155",
    "grid.alpha": 0.5,
    "font.family": "DejaVu Sans",
})


def load_features() -> pd.DataFrame:
    path = PROCESSED_DIR / "features_all.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run: python ml/preprocessing/preprocess.py"
        )
    df = pd.read_csv(path)
    log.info("Loaded %d rows × %d columns from features_all.csv", *df.shape)
    return df


def plot_false_recall_by_condition(df: pd.DataFrame) -> dict:
    """Bar chart: false recall rate per sleep condition."""
    rates = df.groupby("sleep_condition")["lure_recalled"].mean() * 100
    order = ["immediate", "wake", "sleep"]
    rates = rates.reindex([c for c in order if c in rates.index])

    fig, ax = plt.subplots(figsize=(7, 4))
    colours = [PALETTE["secondary"], PALETTE["accent"], PALETTE["primary"]]
    bars = ax.bar(rates.index, rates.values, color=colours[:len(rates)], width=0.5, zorder=3)
    ax.set_ylabel("False Recall Rate (%)")
    ax.set_title("Critical Lure False Recall Rate by Condition", pad=12)
    ax.grid(axis="y", zorder=0)
    ax.set_ylim(0, min(100, rates.max() * 1.3))
    for bar, val in zip(bars, rates.values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                f"{val:.1f}%", ha="center", va="bottom", fontsize=10)
    fig.tight_layout()
    out = ARTIFACTS_DIR / "eda_false_recall_by_condition.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    log.info("Saved: %s", out)
    return rates.round(2).to_dict()


def plot_studied_recall_distribution(df: pd.DataFrame) -> dict:
    """Histogram: distribution of studied-word recall rates per participant."""
    # Participant-level average studied recall rate
    per_participant = df.groupby("participant_id")["studied_recall_rate"].mean()

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(per_participant.values * 100, bins=25, color=PALETTE["secondary"],
            edgecolor=PALETTE["dark"], zorder=3)
    ax.set_xlabel("Studied Word Recall Rate (%)")
    ax.set_ylabel("Number of Participants")
    ax.set_title("Distribution of Studied Word Recall Rate", pad=12)
    ax.grid(axis="y", zorder=0)
    ax.axvline(per_participant.mean() * 100, color=PALETTE["primary"],
               linestyle="--", linewidth=2, label=f"Mean = {per_participant.mean()*100:.1f}%")
    ax.legend()
    fig.tight_layout()
    out = ARTIFACTS_DIR / "eda_studied_recall_distribution.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    log.info("Saved: %s", out)
    return {
        "mean": float(per_participant.mean() * 100),
        "std": float(per_participant.std() * 100),
        "min": float(per_participant.min() * 100),
        "max": float(per_participant.max() * 100),
    }


def plot_false_recall_per_lure(df: pd.DataFrame) -> dict:
    """Bar chart: top 15 lure words by false recall rate."""
    per_lure = (
        df.groupby("lure_word")["lure_recalled"].mean() * 100
    ).sort_values(ascending=False).head(15)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(per_lure.index[::-1], per_lure.values[::-1],
            color=PALETTE["primary"], zorder=3)
    ax.set_xlabel("False Recall Rate (%)")
    ax.set_title("Top 15 Lure Words by False Recall Rate", pad=12)
    ax.grid(axis="x", zorder=0)
    fig.tight_layout()
    out = ARTIFACTS_DIR / "eda_top_lures.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    log.info("Saved: %s", out)
    return per_lure.round(2).to_dict()


def plot_recall_by_serial_position(df: pd.DataFrame) -> dict:
    """Scatter plot: false recall rate vs mean serial position."""
    pos_effect = (
        df.groupby("lure_word")
        .agg(
            false_recall_rate=("lure_recalled", "mean"),
            mean_serial_position=("mean_serial_position", "mean"),
        )
        .dropna()
    )

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(
        pos_effect["mean_serial_position"],
        pos_effect["false_recall_rate"] * 100,
        alpha=0.7, color=PALETTE["accent"], s=40, zorder=3,
    )
    # Add regression line
    x = pos_effect["mean_serial_position"].values
    y = pos_effect["false_recall_rate"].values * 100
    if len(x) > 2:
        m, b = np.polyfit(x, y, 1)
        x_line = np.linspace(x.min(), x.max(), 100)
        ax.plot(x_line, m * x_line + b, color=PALETTE["primary"],
                linewidth=2, label=f"Trend (slope={m:.2f})")
        ax.legend()
    ax.set_xlabel("Mean Serial Position of Recalled Studied Words")
    ax.set_ylabel("False Recall Rate (%)")
    ax.set_title("Serial Position vs. False Recall Rate", pad=12)
    ax.grid(zorder=0)
    fig.tight_layout()
    out = ARTIFACTS_DIR / "eda_serial_position.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    log.info("Saved: %s", out)
    return {
        "correlation": float(pos_effect["mean_serial_position"].corr(
            pos_effect["false_recall_rate"]
        )),
    }


def plot_class_balance(df: pd.DataFrame) -> dict:
    """Pie chart: class balance for the binary classification target."""
    counts = df["lure_recalled"].value_counts()
    labels = ["Not Recalled (0)", "Falsely Recalled (1)"]
    colours = [PALETTE["secondary"], PALETTE["primary"]]

    fig, ax = plt.subplots(figsize=(5, 5))
    wedges, texts, autotexts = ax.pie(
        counts.values, labels=labels, colors=colours,
        autopct="%1.1f%%", startangle=90,
        textprops={"color": PALETTE["text"], "fontsize": 11},
    )
    for at in autotexts:
        at.set_color(PALETTE["dark"])
        at.set_fontweight("bold")
    ax.set_title("Class Balance: Lure Recall (Target)", pad=12)
    fig.tight_layout()
    out = ARTIFACTS_DIR / "eda_class_balance.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    log.info("Saved: %s", out)
    return {
        "n_false_recall_1": int(counts.get(1, 0)),
        "n_false_recall_0": int(counts.get(0, 0)),
        "imbalance_ratio": float(counts.get(0, 0) / max(1, counts.get(1, 0))),
    }


def compute_summary_stats(df: pd.DataFrame) -> dict:
    """Full summary statistics for the EDA report."""
    return {
        "n_rows": len(df),
        "n_participants": int(df["participant_id"].nunique()),
        "n_lure_words": int(df["lure_word"].nunique()),
        "overall_false_recall_rate": float(df["lure_recalled"].mean()),
        "studied_recall_rate_mean": float(df["studied_recall_rate"].mean()),
        "studied_recall_rate_std": float(df["studied_recall_rate"].std()),
        "mean_list_length": float(df["list_length"].mean()),
        "mean_n_lists_per_participant": float(df["n_lure_lists"].mean()),
        "condition_distribution": df["sleep_condition"].value_counts().to_dict(),
        "retention_distribution": df["retention_interval"].value_counts().to_dict(),
        "false_recall_by_condition_pct": {
            k: round(v * 100, 2)
            for k, v in df.groupby("sleep_condition")["lure_recalled"].mean().to_dict().items()
        },
        "false_recall_by_retention_pct": {
            k: round(v * 100, 2)
            for k, v in df.groupby("retention_interval")["lure_recalled"].mean().to_dict().items()
        },
    }


def run_eda() -> None:
    log.info("=" * 60)
    log.info("Memory Illusion Lab — EDA Report")
    log.info("=" * 60)

    df = load_features()

    report = {}
    report["summary"] = compute_summary_stats(df)
    report["false_recall_by_condition"] = plot_false_recall_by_condition(df)
    report["studied_recall_distribution"] = plot_studied_recall_distribution(df)
    report["top_lures_false_recall"] = plot_false_recall_per_lure(df)
    report["serial_position_effect"] = plot_recall_by_serial_position(df)
    report["class_balance"] = plot_class_balance(df)

    out_path = ARTIFACTS_DIR / "eda_report.json"
    with open(out_path, "w") as f:
        json.dump(report, f, indent=2)
    log.info("\nEDA report saved to: %s", out_path)

    log.info("\n--- Key Findings ---")
    log.info("Participants:          %d", report["summary"]["n_participants"])
    log.info("DRM word lists:        %d", report["summary"]["n_lure_words"])
    log.info("False recall rate:     %.1f%%",
             report["summary"]["overall_false_recall_rate"] * 100)
    log.info("Class imbalance ratio: %.2f:1",
             report["class_balance"]["imbalance_ratio"])
    log.info("\n✓ EDA complete.")


if __name__ == "__main__":
    run_eda()
