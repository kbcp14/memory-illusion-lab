"""
Memory Illusion Lab — GRU Model (Primary Deep Learning Model)
=============================================================

WHY GRU FOR THIS PROBLEM:
  Word lists in the DRM paradigm are presented SEQUENTIALLY.
  The ORDER and POSITION of words in the list affects false memory formation —
  words at the end of a list (recency effect) contribute more to critical-lure
  activation than words at the start (primacy effect).

  A GRU processes the sequence [w1, w2, ..., w8] one word at a time, 
  maintaining a hidden state that accumulates semantic information across the list.
  This allows it to capture position-dependent semantic activation — something 
  a feedforward network cannot do with a bag-of-words representation.

ARCHITECTURE:
  Word sequence (len=8)
    → Embedding(vocab_size, embed_dim)      ← word meaning
    → GRU(embed_dim, hidden_dim, layers=2)  ← sequential processing
    → Dropout                               ← regularisation
    → Linear(hidden_dim, 32) → ReLU        ← task-specific layer
    → [concat condition_code, is_delayed]  ← experimental context
    → Linear(34, 1)                         ← binary logit output

EMBEDDINGS:
  - We use a trainable embedding layer (embed_dim=50).
  - The vocabulary has 182 unique words — too small for pretrained GloVe to be
    reliably loaded (GloVe requires finding exact matches for obscure words).
  - We ATTEMPT to initialise from GloVe-50 if glove.6B.50d.txt is available
    in ml/data/external/. If not found, we train from scratch and document this.
  - See ml/data/external/GLOVE_DOWNLOAD.md for download instructions.

Usage:
  python ml/training/train_gru.py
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
from torch.utils.data import DataLoader, Dataset
from sklearn.metrics import (
    accuracy_score, f1_score, roc_auc_score,
    average_precision_score, confusion_matrix,
    precision_recall_curve, roc_curve,
    classification_report,
)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "training"))
from data_utils import (
    load_splits, compute_class_weight, print_split_stats,
    load_word2idx, encode_word_sequence,
)

ARTIFACTS = ROOT / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)
EXTERNAL  = ROOT / "data" / "external"

RANDOM_STATE = 42
torch.manual_seed(RANDOM_STATE)
np.random.seed(RANDOM_STATE)
DEVICE = torch.device("cpu")

EMBED_DIM  = 50
HIDDEN_DIM = 64
N_LAYERS   = 2
MAX_SEQ    = 8
DROPOUT    = 0.3
BATCH_SIZE = 128
LR         = 5e-4
EPOCHS     = 200
PATIENCE   = 20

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


# ── PyTorch Dataset ───────────────────────────────────────────────────────────

class DRMSequenceDataset(Dataset):
    """
    Each sample is:
      sequences:  LongTensor [MAX_SEQ]  — word index sequence
      conditions: FloatTensor [2]       — [sleep_condition_code, is_delayed]
      label:      FloatTensor scalar    — lure_recalled (0 or 1)
    """
    def __init__(self, df, word2idx, max_len=MAX_SEQ):
        self.sequences  = []
        self.conditions = []
        self.labels     = []
        for _, row in df.iterrows():
            seq  = encode_word_sequence(row["studied_words"], word2idx, max_len)
            cond = [float(row["sleep_condition_code"]), float(row["is_delayed"])]
            self.sequences.append(seq)
            self.conditions.append(cond)
            self.labels.append(float(row["lure_recalled"]))

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        return (
            torch.tensor(self.sequences[idx],  dtype=torch.long),
            torch.tensor(self.conditions[idx], dtype=torch.float32),
            torch.tensor(self.labels[idx],     dtype=torch.float32),
        )


# ── GRU Model ─────────────────────────────────────────────────────────────────

class GRUFalseMemoryModel(nn.Module):
    """
    GRU-based sequence model for false recall prediction.

    Takes the sequence of studied words and experimental condition, then
    predicts probability of false recall for the critical lure.
    """
    def __init__(
        self,
        vocab_size: int,
        embed_dim: int = EMBED_DIM,
        hidden_dim: int = HIDDEN_DIM,
        n_layers: int = N_LAYERS,
        dropout: float = DROPOUT,
        pad_idx: int = 0,
        n_conditions: int = 2,
    ):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=pad_idx)
        self.gru = nn.GRU(
            input_size=embed_dim,
            hidden_size=hidden_dim,
            num_layers=n_layers,
            batch_first=True,
            dropout=dropout if n_layers > 1 else 0.0,
            bidirectional=False,  # keep temporal order (position matters)
        )
        self.dropout   = nn.Dropout(dropout)
        self.fc1       = nn.Linear(hidden_dim + n_conditions, 32)
        self.relu      = nn.ReLU()
        self.fc_out    = nn.Linear(32, 1)

    def forward(self, seq: torch.Tensor, cond: torch.Tensor) -> torch.Tensor:
        # seq:  [B, MAX_SEQ]  → embed → [B, MAX_SEQ, embed_dim]
        embedded = self.dropout(self.embedding(seq))
        # GRU output: [B, MAX_SEQ, hidden_dim], hidden: [n_layers, B, hidden_dim]
        _, hidden = self.gru(embedded)
        # Use the last-layer hidden state: [B, hidden_dim]
        h = self.dropout(hidden[-1])
        # Concatenate experimental condition
        h = torch.cat([h, cond], dim=-1)        # [B, hidden_dim + n_conditions]
        h = self.relu(self.fc1(h))
        return self.fc_out(h).squeeze(-1)        # [B] logit


# ── GloVe initialisation ──────────────────────────────────────────────────────

def load_glove_embeddings(word2idx: dict, embed_dim: int) -> np.ndarray | None:
    """
    Try to load GloVe-50 embeddings from ml/data/external/glove.6B.50d.txt.

    Returns embedding matrix if file exists; None if not found.
    Words not in GloVe are kept as random initialisations.
    """
    glove_path = EXTERNAL / "glove.6B.50d.txt"
    if not glove_path.exists():
        print("  GloVe file not found. Using random initialisations.")
        print(f"  To use GloVe, place glove.6B.50d.txt in: {EXTERNAL}")
        print("  Download: https://nlp.stanford.edu/data/glove.6B.zip")
        return None

    print(f"  Loading GloVe embeddings from {glove_path}...")
    glove = {}
    with open(glove_path, encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            word  = parts[0]
            vec   = np.array(parts[1:], dtype=np.float32)
            glove[word] = vec

    vocab_size = len(word2idx)
    matrix     = np.random.normal(0, 0.1, (vocab_size, embed_dim)).astype(np.float32)
    matrix[0]  = 0.0  # PAD stays zero

    n_found = 0
    for word, idx in word2idx.items():
        if word in glove:
            matrix[idx] = glove[word]
            n_found += 1

    print(f"  GloVe hits: {n_found}/{vocab_size} words ({100*n_found/vocab_size:.1f}%)")
    return matrix


# ── Training & evaluation helpers ─────────────────────────────────────────────

def train_epoch(model, loader, optimiser, criterion):
    model.train()
    total = 0.0
    for seq, cond, label in loader:
        optimiser.zero_grad()
        logit = model(seq, cond)
        loss  = criterion(logit, label)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimiser.step()
        total += loss.item() * len(label)
    return total / len(loader.dataset)


def eval_epoch(model, loader, criterion):
    model.eval()
    total, probs_all, labels_all = 0.0, [], []
    with torch.no_grad():
        for seq, cond, label in loader:
            logit = model(seq, cond)
            loss  = criterion(logit, label)
            total += loss.item() * len(label)
            probs_all.append(torch.sigmoid(logit).numpy())
            labels_all.append(label.numpy())
    return (
        total / len(loader.dataset),
        np.concatenate(probs_all),
        np.concatenate(labels_all),
    )


def tune_threshold(y_true, y_prob):
    p, r, t = precision_recall_curve(y_true, y_prob)
    f1 = 2 * p * r / np.maximum(p + r, 1e-9)
    idx = np.argmax(f1[:-1])
    return float(t[idx])


def evaluate_metrics(y_true, y_prob, threshold, name, tag):
    y_pred = (y_prob >= threshold).astype(int)
    acc  = accuracy_score(y_true, y_pred)
    roc  = roc_auc_score(y_true, y_prob)
    pr   = average_precision_score(y_true, y_prob)
    f1   = f1_score(y_true, y_pred, zero_division=0)
    cm   = confusion_matrix(y_true, y_pred)
    rep  = classification_report(y_true, y_pred, output_dict=True, zero_division=0)

    print(f"  {name} | acc={acc:.4f} ROC-AUC={roc:.4f} PR-AUC={pr:.4f} F1={f1:.4f}")
    print(f"  CM:\n{cm}")

    # Charts
    _save_confusion(cm, name, f"gru_{tag}")
    _save_roc(y_true, y_prob, roc, name, f"gru_{tag}")
    _save_pr(y_true, y_prob, pr, name, f"gru_{tag}")

    pos_rep = rep.get("1", rep.get(1, {"precision": 0.0, "recall": 0.0}))
    return {
        "accuracy": float(acc), "roc_auc": float(roc),
        "pr_auc": float(pr), "f1": float(f1),
        "precision": float(pos_rep.get("precision", 0.0)),
        "recall":    float(pos_rep.get("recall",    0.0)),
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


def _save_loss_curves(train_losses, val_losses, tag):
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(train_losses, color=PALETTE["secondary"], lw=2, label="Train Loss")
    ax.plot(val_losses,   color=PALETTE["primary"],   lw=2, label="Val Loss")
    ax.set_xlabel("Epoch"); ax.set_ylabel("BCE Loss")
    ax.set_title(f"GRU Training Curves ({tag})", pad=8)
    ax.legend(); ax.grid(True)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / f"training_loss_gru_{tag}.png",
                dpi=150, bbox_inches="tight")
    plt.close(fig)


# ── Main training function ────────────────────────────────────────────────────

def train_gru(train_df, val_df, test_df, word2idx, model_tag="pre_recall"):
    """
    model_tag='pre_recall'  → sequence + condition only (no recall-derived features)
    model_tag='post_recall' → same architecture; post-recall features cannot directly
                              be fed into the GRU without redesign, so we note this
                              limitation and use GRU only for the pre-recall setting.
    """
    print(f"\n{'='*60}")
    print(f"GRU Model — {model_tag.upper()}")
    print(f"Embed dim={EMBED_DIM}  Hidden={HIDDEN_DIM}  Layers={N_LAYERS}")
    print(f"{'='*60}")

    # Datasets
    train_ds = DRMSequenceDataset(train_df, word2idx)
    val_ds   = DRMSequenceDataset(val_df,   word2idx)
    test_ds  = DRMSequenceDataset(test_df,  word2idx)

    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True)
    val_loader   = DataLoader(val_ds,   batch_size=512)
    test_loader  = DataLoader(test_ds,  batch_size=512)

    # Class weight
    y_tr         = train_df["lure_recalled"].values
    pos_weight   = compute_class_weight(y_tr)
    print(f"pos_weight: {pos_weight:.2f}")

    # Model
    vocab_size = len(word2idx)
    model      = GRUFalseMemoryModel(vocab_size).to(DEVICE)

    # Try GloVe init
    glove_matrix = load_glove_embeddings(word2idx, EMBED_DIM)
    glove_used   = False
    if glove_matrix is not None:
        model.embedding.weight.data.copy_(torch.tensor(glove_matrix))
        model.embedding.weight.requires_grad = True  # fine-tune
        glove_used = True
        print("  GloVe embeddings loaded and set to fine-tune.")

    n_params = sum(p.numel() for p in model.parameters())
    print(f"  Model parameters: {n_params:,}")

    criterion = nn.BCEWithLogitsLoss(pos_weight=torch.tensor(pos_weight))
    optimiser = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimiser, patience=8, factor=0.5, min_lr=1e-5,
    )

    best_val_loss = float("inf")
    best_state    = None
    patience_ctr  = 0
    train_losses, val_losses = [], []

    for epoch in range(1, EPOCHS + 1):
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
            if patience_ctr >= PATIENCE:
                print(f"  Early stopping at epoch {epoch}")
                break

        if epoch % 25 == 0 or epoch == 1:
            va_roc = roc_auc_score(va_labels, va_probs)
            print(f"  Epoch {epoch:3d} | train={tr_loss:.4f} val={va_loss:.4f} "
                  f"val_roc={va_roc:.4f}")

    model.load_state_dict(best_state)
    print(f"  Epochs trained: {len(train_losses)}")
    _save_loss_curves(train_losses, val_losses, model_tag)

    # Save checkpoint
    torch.save({
        "state_dict":  best_state,
        "vocab_size":  vocab_size,
        "embed_dim":   EMBED_DIM,
        "hidden_dim":  HIDDEN_DIM,
        "n_layers":    N_LAYERS,
        "dropout":     DROPOUT,
        "model_tag":   model_tag,
        "glove_used":  glove_used,
        "n_params":    n_params,
    }, ARTIFACTS / f"gru_{model_tag}.pt")
    print(f"  Checkpoint saved: gru_{model_tag}.pt")

    # Threshold from val
    _, va_probs, va_labels = eval_epoch(model, val_loader, criterion)
    threshold = tune_threshold(va_labels, va_probs)
    print(f"  Val threshold: {threshold:.4f}")

    # Evaluate
    print(f"\n--- Evaluation ---")
    _, val_probs, val_true  = eval_epoch(model, val_loader,  criterion)
    _, test_probs, test_true = eval_epoch(model, test_loader, criterion)
    val_met  = evaluate_metrics(val_true,  val_probs,  threshold, "Val",  model_tag)
    test_met = evaluate_metrics(test_true, test_probs, threshold, "Test", model_tag)

    return {
        "model":        "gru",
        "setting":      model_tag,
        "epochs_trained": len(train_losses),
        "glove_used":   glove_used,
        "n_params":     n_params,
        "val":  val_met,
        "test": test_met,
    }


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Loading data and word2idx...")
    train, val, test, _ = load_splits(encode_lure=False)  # GRU uses word embeddings
    print_split_stats(train, val, test)
    word2idx = load_word2idx()
    print(f"Vocabulary size: {len(word2idx)}")

    # Create GloVe download instructions
    ext_dir = EXTERNAL
    ext_dir.mkdir(exist_ok=True)
    glove_readme = ext_dir / "GLOVE_DOWNLOAD.md"
    if not glove_readme.exists():
        glove_readme.write_text(
            "# GloVe Embeddings\n\n"
            "To use pretrained GloVe-50 embeddings:\n\n"
            "1. Download from https://nlp.stanford.edu/data/glove.6B.zip\n"
            "2. Extract glove.6B.50d.txt\n"
            "3. Place it in this directory: ml/data/external/glove.6B.50d.txt\n"
            "4. Re-run: python ml/training/train_gru.py\n\n"
            "If not present, the GRU trains with random embedding initialisation.\n"
        )

    t0 = time.time()
    # GRU is a pre-recall model by design (sequence-based)
    # Post-recall analysis uses RF/FFNN which handle tabular features better
    res = train_gru(train, val, test, word2idx, model_tag="pre_recall")
    elapsed = time.time() - t0

    all_results = {
        "model": "gru",
        "training_time_seconds": elapsed,
        "pre_recall": res,
        "note": (
            "GRU is trained on pre-recall features only. "
            "Post-recall analysis (studied_recall_rate) is covered by RF and FFNN."
        ),
    }
    with open(ARTIFACTS / "gru_metrics.json", "w") as f:
        json.dump(all_results, f, indent=2)

    print(f"\n{'='*60}")
    print("GRU SUMMARY (pre-recall)")
    print(f"  Test ROC-AUC : {res['test']['roc_auc']:.4f}")
    print(f"  Test PR-AUC  : {res['test']['pr_auc']:.4f}")
    print(f"  Test F1      : {res['test']['f1']:.4f}")
    print(f"  Test Accuracy: {res['test']['accuracy']:.4f}")
    print(f"  Training time: {elapsed:.1f}s")
    print(f"  Results saved: {ARTIFACTS}/gru_metrics.json")


if __name__ == "__main__":
    main()
