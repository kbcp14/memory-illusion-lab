"""
Memory Illusion Lab — Feedforward Neural Network
=================================================

Architecture:
  Input → Linear(d, 64) → BatchNorm → ReLU → Dropout(0.3)
       → Linear(64, 32) → ReLU → Dropout(0.2)
       → Linear(32, 1)   [logit output]

  BCEWithLogitsLoss with pos_weight for class imbalance.
  Adam optimiser + ReduceLROnPlateau scheduler.
  Early stopping on validation loss (patience=15).

Two prediction settings:
  - pre_recall:  no recall-derived features (MODEL A)
  - post_recall: adds studied_recall_rate etc. (MODEL B)

Usage:
  python ml/training/train_feedforward.py
"""

import json
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.metrics import (
    accuracy_score, f1_score, roc_auc_score,
    average_precision_score, confusion_matrix,
    precision_recall_curve, roc_curve,
)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "training"))
from data_utils import (
    load_splits, get_feature_matrix, compute_class_weight, print_split_stats,
)

ARTIFACTS = ROOT / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)

RANDOM_STATE = 42
torch.manual_seed(RANDOM_STATE)
np.random.seed(RANDOM_STATE)

DEVICE = torch.device("cpu")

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


# ── Model definition ──────────────────────────────────────────────────────────

class FeedforwardNet(nn.Module):
    """
    Simple feedforward classifier for tabular DRM features.

    Deeper than 2 layers is not justified on 9,760 rows; keeps it interpretable.
    BatchNorm helps with varying feature scales.
    """
    def __init__(self, input_dim: int, dropout1: float = 0.3, dropout2: float = 0.2):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(dropout1),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Dropout(dropout2),
            nn.Linear(32, 1),  # logit output
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)


# ── Training loop ─────────────────────────────────────────────────────────────

def train_epoch(
    model: FeedforwardNet,
    loader: DataLoader,
    optimiser: torch.optim.Adam,
    criterion: nn.BCEWithLogitsLoss,
) -> float:
    model.train()
    total_loss = 0.0
    for X_batch, y_batch in loader:
        optimiser.zero_grad()
        logits = model(X_batch)
        loss   = criterion(logits, y_batch.float())
        loss.backward()
        optimiser.step()
        total_loss += loss.item() * len(y_batch)
    return total_loss / len(loader.dataset)


def eval_epoch(
    model: FeedforwardNet,
    loader: DataLoader,
    criterion: nn.BCEWithLogitsLoss,
) -> tuple[float, np.ndarray, np.ndarray]:
    model.eval()
    total_loss = 0.0
    all_probs, all_labels = [], []
    with torch.no_grad():
        for X_batch, y_batch in loader:
            logits = model(X_batch)
            loss   = criterion(logits, y_batch.float())
            total_loss += loss.item() * len(y_batch)
            probs = torch.sigmoid(logits).cpu().numpy()
            all_probs.append(probs)
            all_labels.append(y_batch.cpu().numpy())
    return (
        total_loss / len(loader.dataset),
        np.concatenate(all_probs),
        np.concatenate(all_labels),
    )


def tune_threshold(y_true: np.ndarray, y_prob: np.ndarray) -> float:
    p, r, thresholds = precision_recall_curve(y_true, y_prob)
    f1 = 2 * p * r / np.maximum(p + r, 1e-9)
    idx = np.argmax(f1[:-1])
    return float(thresholds[idx])


def evaluate_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float,
    name: str,
    model_tag: str,
) -> dict:
    y_pred = (y_prob >= threshold).astype(int)
    acc  = accuracy_score(y_true, y_pred)
    roc  = roc_auc_score(y_true, y_prob)
    pr   = average_precision_score(y_true, y_prob)
    f1   = f1_score(y_true, y_pred, zero_division=0)
    cm   = confusion_matrix(y_true, y_pred)
    from sklearn.metrics import classification_report
    report = classification_report(y_true, y_pred, output_dict=True, zero_division=0)

    print(f"\n  {name} | acc={acc:.4f} ROC-AUC={roc:.4f} PR-AUC={pr:.4f} F1={f1:.4f}")
    print(f"  Confusion matrix:\n{cm}")

    # Save charts
    _save_confusion(cm, name, f"ffnn_{model_tag}")
    _save_roc(y_true, y_prob, roc, name, f"ffnn_{model_tag}")
    _save_pr(y_true, y_prob, pr, name, f"ffnn_{model_tag}")

    pos_report = report.get("1", report.get(1, {"precision": 0.0, "recall": 0.0}))
    return {
        "accuracy": float(acc), "roc_auc": float(roc),
        "pr_auc": float(pr), "f1": float(f1),
        "precision": float(pos_report.get("precision", 0.0)),
        "recall":    float(pos_report.get("recall", 0.0)),
        "threshold": float(threshold),
        "confusion_matrix": cm.tolist(),
    }


def _save_confusion(cm, name, tag):
    fig, ax = plt.subplots(figsize=(4, 4))
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, cm[i, j], ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else PALETTE["text"],
                    fontsize=14, fontweight="bold")
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.set_xticklabels(["Pred 0", "Pred 1"])
    ax.set_yticklabels(["True 0", "True 1"])
    ax.set_title(f"Confusion Matrix\n{tag} ({name})", pad=8)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / f"confusion_matrix_{tag}_{name.lower()}.png",
                dpi=150, bbox_inches="tight")
    plt.close(fig)


def _save_roc(y_true, y_prob, auc, name, tag):
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot(fpr, tpr, color=PALETTE["primary"], lw=2, label=f"AUC={auc:.3f}")
    ax.plot([0, 1], [0, 1], "k--", lw=1, alpha=0.5)
    ax.set_xlabel("FPR"); ax.set_ylabel("TPR")
    ax.set_title(f"ROC Curve — {tag} ({name})", pad=8)
    ax.legend(); ax.grid(True)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / f"roc_curve_{tag}_{name.lower()}.png",
                dpi=150, bbox_inches="tight")
    plt.close(fig)


def _save_pr(y_true, y_prob, auc, name, tag):
    p, r, _ = precision_recall_curve(y_true, y_prob)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot(r, p, color=PALETTE["accent"], lw=2, label=f"AP={auc:.3f}")
    ax.axhline(y_true.mean(), color="gray", linestyle="--", lw=1,
               label=f"Baseline={y_true.mean():.3f}")
    ax.set_xlabel("Recall"); ax.set_ylabel("Precision")
    ax.set_title(f"PR Curve — {tag} ({name})", pad=8)
    ax.legend(); ax.grid(True)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / f"precision_recall_{tag}_{name.lower()}.png",
                dpi=150, bbox_inches="tight")
    plt.close(fig)


def _save_loss_curves(train_losses, val_losses, model_tag):
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(train_losses, color=PALETTE["secondary"], lw=2, label="Train Loss")
    ax.plot(val_losses,   color=PALETTE["primary"],   lw=2, label="Val Loss")
    ax.set_xlabel("Epoch"); ax.set_ylabel("BCE Loss")
    ax.set_title(f"Training Curves — {model_tag}", pad=8)
    ax.legend(); ax.grid(True)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / f"training_loss_ffnn_{model_tag}.png",
                dpi=150, bbox_inches="tight")
    plt.close(fig)


# ── Train one setting ─────────────────────────────────────────────────────────

def train_and_evaluate(
    train_df, val_df, test_df,
    model_tag: str,
    epochs: int = 150,
    batch_size: int = 256,
    lr: float = 1e-3,
    patience: int = 15,
) -> dict:

    X_tr, y_tr, feat_names = get_feature_matrix(train_df, model=model_tag)
    X_va, y_va, _          = get_feature_matrix(val_df,   model=model_tag)
    X_te, y_te, _          = get_feature_matrix(test_df,  model=model_tag)

    pos_weight = compute_class_weight(y_tr)
    print(f"\n{'='*60}")
    print(f"Feedforward NN — {model_tag.upper()}")
    print(f"Input dim: {X_tr.shape[1]} | Features: {feat_names}")
    print(f"pos_weight: {pos_weight:.2f}")
    print(f"{'='*60}")

    # Tensors
    make_ds = lambda X, y: TensorDataset(
        torch.tensor(X, dtype=torch.float32),
        torch.tensor(y, dtype=torch.float32),
    )
    train_loader = DataLoader(make_ds(X_tr, y_tr), batch_size=batch_size, shuffle=True)
    val_loader   = DataLoader(make_ds(X_va, y_va), batch_size=512)
    test_loader  = DataLoader(make_ds(X_te, y_te), batch_size=512)

    model     = FeedforwardNet(X_tr.shape[1]).to(DEVICE)
    criterion = nn.BCEWithLogitsLoss(pos_weight=torch.tensor(pos_weight))
    optimiser = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimiser, patience=7, factor=0.5, min_lr=1e-5,
    )

    # Training loop with early stopping
    best_val_loss = float("inf")
    best_state    = None
    patience_ctr  = 0
    train_losses, val_losses = [], []

    for epoch in range(1, epochs + 1):
        tr_loss = train_epoch(model, train_loader, optimiser, criterion)
        va_loss, va_probs, va_labels = eval_epoch(model, val_loader, criterion)
        scheduler.step(va_loss)
        train_losses.append(tr_loss)
        val_losses.append(va_loss)

        if va_loss < best_val_loss:
            best_val_loss = va_loss
            best_state    = {k: v.clone() for k, v in model.state_dict().items()}
            patience_ctr  = 0
        else:
            patience_ctr += 1
            if patience_ctr >= patience:
                print(f"  Early stopping at epoch {epoch}")
                break

        if epoch % 20 == 0 or epoch == 1:
            va_roc = roc_auc_score(va_labels, va_probs)
            print(f"  Epoch {epoch:3d} | train_loss={tr_loss:.4f} "
                  f"val_loss={va_loss:.4f} val_roc={va_roc:.4f}")

    # Restore best model
    model.load_state_dict(best_state)
    torch.save(
        {"state_dict": best_state, "input_dim": X_tr.shape[1],
         "model_tag": model_tag, "features": feat_names},
        ARTIFACTS / f"feedforward_{model_tag}.pt",
    )
    print(f"  Best model saved. Epochs trained: {len(train_losses)}")
    _save_loss_curves(train_losses, val_losses, model_tag)

    # Threshold from val
    _, va_probs, va_labels = eval_epoch(model, val_loader, criterion)
    threshold = tune_threshold(va_labels, va_probs)

    # Evaluate
    print(f"\n--- Evaluation ({model_tag}) ---")
    _, val_probs, val_true = eval_epoch(model, val_loader, criterion)
    _, test_probs, test_true = eval_epoch(model, test_loader, criterion)
    val_met  = evaluate_metrics(val_true,  val_probs,  threshold, "Val",  model_tag)
    test_met = evaluate_metrics(test_true, test_probs, threshold, "Test", model_tag)

    return {
        "model":    "feedforward_nn",
        "setting":  model_tag,
        "features": feat_names,
        "epochs_trained": len(train_losses),
        "val":      val_met,
        "test":     test_met,
    }


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Loading data...")
    train, val, test, _ = load_splits(encode_lure=True)
    print_split_stats(train, val, test)

    t0 = time.time()
    res_pre  = train_and_evaluate(train, val, test, "pre_recall")
    res_post = train_and_evaluate(train, val, test, "post_recall")
    elapsed  = time.time() - t0

    all_results = {
        "model": "feedforward_nn",
        "training_time_seconds": elapsed,
        "pre_recall":  res_pre,
        "post_recall": res_post,
    }
    with open(ARTIFACTS / "ffnn_metrics.json", "w") as f:
        json.dump(all_results, f, indent=2)

    print(f"\n{'='*60}")
    print("FEEDFORWARD NN SUMMARY")
    for tag, res in [("PRE-RECALL", res_pre), ("POST-RECALL", res_post)]:
        print(f"\n  {tag}:")
        print(f"    Test ROC-AUC : {res['test']['roc_auc']:.4f}")
        print(f"    Test PR-AUC  : {res['test']['pr_auc']:.4f}")
        print(f"    Test F1      : {res['test']['f1']:.4f}")
        print(f"    Test Accuracy: {res['test']['accuracy']:.4f}")
    print(f"\n  Training time: {elapsed:.1f}s")
    print(f"  Results saved: {ARTIFACTS}/ffnn_metrics.json")


if __name__ == "__main__":
    main()
