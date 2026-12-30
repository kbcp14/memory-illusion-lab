# -*- coding: utf-8 -*-
# PYTHONIOENCODING=utf-8
import os; os.environ.setdefault("PYTHONIOENCODING", "utf-8")
"""
Memory Illusion Lab — Data Preprocessing Pipeline
===================================================

Processes the DRM false memory dataset from OSF (https://osf.io/p5jrh/)
into clean internal formats ready for model training.

ACTUAL column names verified from the downloaded files:

full.csv:
  order, Experiment.ID, Participant.Private.ID, Participant.Browser,
  Participant.Monitor.Size, Participant.Viewport.Size, order_of_response,
  response, lure_recalled, studied_recalled, all, intrusion,
  spelling, duplicated, original_response

lure_final.csv:
  order, Delay, Test.Time, Participant.Private.ID, lure_word,
  original_response, lure_recalled

studied_final.csv:
  order, Delay, Test.Time, Participant.Private.ID, studied_word,
  original_response, studied_recalled

DRMwordlists_used.csv:
  answer, lure, position_in_list

Order_of_Presentation.csv:
  Experiment ID, Participant Private ID, Task Name, Trial Number,
  unpresented_lure, word
"""

import json
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import LabelEncoder

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Step 1: Load raw files
# ---------------------------------------------------------------------------

def load_raw_data() -> dict[str, pd.DataFrame]:
    """Load all raw CSV files. Raise if a required file is missing."""
    required = {
        "full": RAW_DIR / "full.csv",
        "lure": RAW_DIR / "lure_final.csv",
        "studied": RAW_DIR / "studied_final.csv",
        "wordlists": RAW_DIR / "DRMwordlists_used.csv",
        "presentation": RAW_DIR / "Order_of_Presentation.csv",
    }
    dfs: dict[str, pd.DataFrame] = {}
    for key, path in required.items():
        if not path.exists():
            raise FileNotFoundError(
                f"Required data file not found: {path}\n"
                "Run: python ml/preprocessing/download_data.py"
            )
        log.info("Loading %s (%s bytes)…", path.name, f"{path.stat().st_size:,}")
        dfs[key] = pd.read_csv(path)
        log.info("  → %d rows × %d columns", *dfs[key].shape)
    return dfs


# ---------------------------------------------------------------------------
# Step 2: Parse conditions from Experiment.ID / Delay / Test.Time
# ---------------------------------------------------------------------------

def parse_condition(df: pd.DataFrame, id_col: str = "Experiment.ID") -> pd.DataFrame:
    """
    Extract retention_interval and test_session from Experiment.ID.

    Experiment.ID format examples: delay_AM, nodelay_PM, delay_PM, nodelay_AM

      delay   = 12 hours between study and test
      nodelay = immediate recall (< 30 min)
      AM      = test session in the morning
      PM      = test session in the afternoon/evening

    The critical manipulation for false memory is 'delay' vs 'nodelay':
    - nodelay → immediate recall
    - delay_AM → studied in PM, slept overnight, tested in AM (sleep condition)
    - delay_PM → studied in AM, stayed awake, tested in PM (wake condition)
    """
    if id_col not in df.columns:
        # lure_final / studied_final use Delay + Test.Time
        df = df.copy()
        df["retention_interval"] = df["Delay"].map(
            {"delay": "12h", "nodelay": "immediate"}
        )
        df["test_session"] = df["Test.Time"]
        # sleep vs wake
        # delay_AM  = sleep group (studied PM → tested AM after sleep)
        # delay_PM  = wake group  (studied AM → tested PM, no sleep)
        df["sleep_condition"] = np.where(
            (df["Delay"] == "delay") & (df["Test.Time"] == "AM"),
            "sleep",
            np.where(
                (df["Delay"] == "delay") & (df["Test.Time"] == "PM"),
                "wake",
                "immediate",
            ),
        )
    else:
        df = df.copy()
        parts = df[id_col].str.lower().str.split("_", expand=True)
        df["retention_interval"] = parts[0].map({"delay": "12h", "nodelay": "immediate"})
        df["test_session"] = parts[1].str.upper()
        df["sleep_condition"] = np.where(
            (df["retention_interval"] == "12h") & (df["test_session"] == "AM"),
            "sleep",
            np.where(
                (df["retention_interval"] == "12h") & (df["test_session"] == "PM"),
                "wake",
                "immediate",
            ),
        )
    return df


# ---------------------------------------------------------------------------
# Step 3: Build participant-level lure dataset for ML
# ---------------------------------------------------------------------------

def build_participant_lure_features(
    lure_df: pd.DataFrame,
    studied_df: pd.DataFrame,
    wordlists_df: pd.DataFrame,
    presentation_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Build one row per (participant, lure_word) with:
      - lure_recalled          : binary target (0/1)
      - retention_interval     : '12h' or 'immediate'
      - sleep_condition        : 'sleep', 'wake', 'immediate'
      - studied_recall_rate    : fraction of studied words recalled for this list
      - list_length            : number of studied words in the list
      - n_lure_lists           : total number of lists the participant studied
      - position_effect        : mean serial position of studied words recalled
      - lure_word              : the critical lure (string, for embedding)
      - studied_words          : space-separated studied words for the list

    This feature set is used by:
      (a) Random Forest / feedforward NN  → flattened numeric features
      (b) GRU                             → studied word sequence as input
    """
    log.info("Parsing conditions …")
    lure_df = parse_condition(lure_df)
    studied_df = parse_condition(studied_df)

    # Build a mapping: lure_word → list of studied words (from DRM lists file)
    # DRMwordlists_used.csv: answer (studied_word), lure (critical_lure), position_in_list
    wordlist_map: dict[str, list[str]] = {}
    for lure, grp in wordlists_df.groupby("lure"):
        ordered = grp.sort_values("position_in_list")["answer"].tolist()
        wordlist_map[lure] = ordered
    log.info("Loaded %d DRM word lists.", len(wordlist_map))

    # Participant-level studied recall rates per lure list
    # For each participant × lure, compute how many of *that list's* studied
    # words were recalled (uses Order_of_Presentation to know which list)
    # ---
    # Order_of_Presentation columns (note: spaces in names)
    pres_df = presentation_df.rename(
        columns={
            "Experiment ID": "Experiment_ID",
            "Participant Private ID": "Participant_Private_ID",
        }
    )
    pres_df["Participant_Private_ID"] = pres_df["Participant_Private_ID"].astype(str)
    pres_df["unpresented_lure"] = pres_df["unpresented_lure"].str.strip().str.lower()
    pres_df["word"] = pres_df["word"].str.strip().str.lower()

    # studied_final columns: Participant.Private.ID, studied_word, studied_recalled
    studied_df["Participant.Private.ID"] = studied_df["Participant.Private.ID"].astype(str)
    studied_df["studied_word"] = studied_df["studied_word"].str.strip().str.lower()

    # lure_final columns: Participant.Private.ID, lure_word, lure_recalled
    lure_df["Participant.Private.ID"] = lure_df["Participant.Private.ID"].astype(str)
    lure_df["lure_word"] = lure_df["lure_word"].str.strip().str.lower()

    # For each participant, compute studied recall rate per lure list
    # Join presentation order with studied recall
    pres_studied = pres_df.merge(
        studied_df[["Participant.Private.ID", "studied_word", "studied_recalled"]].rename(
            columns={"Participant.Private.ID": "Participant_Private_ID"}
        ),
        on=["Participant_Private_ID"],
        how="left",
        suffixes=("_pres", "_recall"),
    )
    # Keep only rows where the presented word matches the recalled word key
    pres_studied = pres_studied[
        pres_studied["word"] == pres_studied["studied_word"]
    ].drop_duplicates(["Participant_Private_ID", "unpresented_lure", "word"])

    # Compute recall rate per (participant, lure)
    list_recall_rate = (
        pres_studied.groupby(["Participant_Private_ID", "unpresented_lure"])["studied_recalled"]
        .agg(["sum", "count"])
        .rename(columns={"sum": "n_studied_recalled", "count": "list_length"})
        .reset_index()
    )
    list_recall_rate["studied_recall_rate"] = (
        list_recall_rate["n_studied_recalled"] / list_recall_rate["list_length"]
    )

    # Compute mean serial position of recalled words per list per participant
    pres_studied_recalled = pres_studied[pres_studied["studied_recalled"] == 1].copy()
    # Join with Trial Number to get serial position
    pos_effect = (
        pres_studied_recalled.groupby(["Participant_Private_ID", "unpresented_lure"])[
            "Trial Number"
        ]
        .mean()
        .reset_index()
        .rename(columns={"Trial Number": "mean_serial_position"})
    )

    # Number of lists per participant
    n_lists = (
        pres_df.groupby("Participant_Private_ID")["unpresented_lure"]
        .nunique()
        .reset_index()
        .rename(columns={"unpresented_lure": "n_lure_lists"})
    )

    # Assemble the main feature table from lure_final
    df = lure_df[
        [
            "Participant.Private.ID",
            "lure_word",
            "lure_recalled",
            "retention_interval",
            "sleep_condition",
        ]
    ].copy()
    df = df.rename(columns={"Participant.Private.ID": "participant_id"})

    # Join list recall rate
    df = df.merge(
        list_recall_rate.rename(
            columns={
                "Participant_Private_ID": "participant_id",
                "unpresented_lure": "lure_word",
            }
        ),
        on=["participant_id", "lure_word"],
        how="left",
    )

    # Join position effect
    df = df.merge(
        pos_effect.rename(
            columns={
                "Participant_Private_ID": "participant_id",
                "unpresented_lure": "lure_word",
            }
        ),
        on=["participant_id", "lure_word"],
        how="left",
    )

    # Join n_lists
    df = df.merge(
        n_lists.rename(columns={"Participant_Private_ID": "participant_id"}),
        on="participant_id",
        how="left",
    )

    # Add studied word sequence (for GRU) from wordlist_map
    df["studied_words"] = df["lure_word"].map(
        lambda lure: " ".join(wordlist_map.get(lure, []))
    )

    # Fill missing numeric features with column medians (keeps original unchanged)
    for col in ["studied_recall_rate", "list_length", "mean_serial_position", "n_lure_lists"]:
        median_val = df[col].median()
        n_missing = df[col].isna().sum()
        if n_missing > 0:
            log.warning("  Filling %d missing values in '%s' with median=%.4f", n_missing, col, median_val)
        df[col] = df[col].fillna(median_val)

    # Encode sleep_condition as numeric
    condition_map = {"immediate": 0, "wake": 1, "sleep": 2}
    df["sleep_condition_code"] = df["sleep_condition"].map(condition_map)

    # Encode retention_interval as binary
    df["is_delayed"] = (df["retention_interval"] == "12h").astype(int)

    log.info("Feature table: %d rows × %d columns", *df.shape)
    log.info("Participants: %d", df["participant_id"].nunique())
    log.info("Lure words:   %d", df["lure_word"].nunique())
    log.info("False recall rate: %.4f", df["lure_recalled"].mean())

    return df


# ---------------------------------------------------------------------------
# Step 4: Participant-independent train/val/test split
# ---------------------------------------------------------------------------

def participant_split(
    df: pd.DataFrame,
    test_size: float = 0.15,
    val_size: float = 0.15,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Split by participant ID to prevent data leakage.

    Uses GroupShuffleSplit: all rows for a given participant end up in
    exactly one split. This ensures the model must generalise to
    *new people*, not just new responses from the same people.
    """
    participants = df["participant_id"].unique()
    log.info("Splitting %d participants (test=%.0f%%, val=%.0f%%) …",
             len(participants), test_size * 100, val_size * 100)

    gss = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_state)
    train_val_idx, test_idx = next(gss.split(df, groups=df["participant_id"]))

    df_train_val = df.iloc[train_val_idx]
    df_test = df.iloc[test_idx]

    gss2 = GroupShuffleSplit(
        n_splits=1,
        test_size=val_size / (1 - test_size),
        random_state=random_state,
    )
    train_idx, val_idx = next(
        gss2.split(df_train_val, groups=df_train_val["participant_id"])
    )

    df_train = df_train_val.iloc[train_idx]
    df_val = df_train_val.iloc[val_idx]

    log.info(
        "Split sizes — train: %d (%.1f%%)  val: %d (%.1f%%)  test: %d (%.1f%%)",
        len(df_train), 100 * len(df_train) / len(df),
        len(df_val), 100 * len(df_val) / len(df),
        len(df_test), 100 * len(df_test) / len(df),
    )
    log.info(
        "Participants — train: %d  val: %d  test: %d",
        df_train["participant_id"].nunique(),
        df_val["participant_id"].nunique(),
        df_test["participant_id"].nunique(),
    )
    return df_train, df_val, df_test


# ---------------------------------------------------------------------------
# Step 5: Save processed datasets + metadata
# ---------------------------------------------------------------------------

def save_processed(
    df_all: pd.DataFrame,
    df_train: pd.DataFrame,
    df_val: pd.DataFrame,
    df_test: pd.DataFrame,
    wordlists_df: pd.DataFrame,
    wordlist_map: dict[str, list[str]],
) -> None:
    df_all.to_csv(PROCESSED_DIR / "features_all.csv", index=False)
    df_train.to_csv(PROCESSED_DIR / "features_train.csv", index=False)
    df_val.to_csv(PROCESSED_DIR / "features_val.csv", index=False)
    df_test.to_csv(PROCESSED_DIR / "features_test.csv", index=False)
    wordlists_df.to_csv(PROCESSED_DIR / "wordlists_clean.csv", index=False)

    # Save vocabulary (all unique words that appear in studied lists)
    all_words = set()
    for words in wordlist_map.values():
        all_words.update(words)
    all_words.update(wordlist_map.keys())  # include lure words themselves
    vocab = sorted(all_words)
    with open(ARTIFACTS_DIR / "vocab.json", "w") as f:
        json.dump(vocab, f, indent=2)

    # Save word-to-index mapping
    word2idx = {w: i + 1 for i, w in enumerate(vocab)}  # 0 reserved for PAD
    word2idx["<PAD>"] = 0
    word2idx["<UNK>"] = len(word2idx)
    with open(ARTIFACTS_DIR / "word2idx.json", "w") as f:
        json.dump(word2idx, f, indent=2)

    # Save DRM word lists (for experiment inference)
    with open(ARTIFACTS_DIR / "drm_wordlists.json", "w") as f:
        json.dump(wordlist_map, f, indent=2)

    # Save dataset statistics (for the dashboard)
    stats = {
        "n_total_rows": len(df_all),
        "n_participants": int(df_all["participant_id"].nunique()),
        "n_lure_words": int(df_all["lure_word"].nunique()),
        "false_recall_rate": float(df_all["lure_recalled"].mean()),
        "false_recall_rate_immediate": float(
            df_all[df_all["retention_interval"] == "immediate"]["lure_recalled"].mean()
        ),
        "false_recall_rate_delayed": float(
            df_all[df_all["retention_interval"] == "12h"]["lure_recalled"].mean()
        ),
        "false_recall_by_condition": df_all.groupby("sleep_condition")["lure_recalled"]
            .mean().round(4).to_dict(),
        "n_train_participants": int(df_train["participant_id"].nunique()),
        "n_val_participants": int(df_val["participant_id"].nunique()),
        "n_test_participants": int(df_test["participant_id"].nunique()),
        "class_balance": {
            "false_recall_1": int(df_all["lure_recalled"].sum()),
            "false_recall_0": int((df_all["lure_recalled"] == 0).sum()),
        },
        "vocab_size": len(word2idx),
        "n_drm_lists": len(wordlist_map),
        "conditions": {
            "immediate": int((df_all["retention_interval"] == "immediate").sum()),
            "delayed_12h": int((df_all["retention_interval"] == "12h").sum()),
        },
        "mean_studied_recall_rate": float(df_all["studied_recall_rate"].mean()),
        "mean_list_length": float(df_all["list_length"].mean()),
    }
    with open(ARTIFACTS_DIR / "dataset_stats.json", "w") as f:
        json.dump(stats, f, indent=2)

    log.info("Saved processed files to: %s", PROCESSED_DIR)
    log.info("Saved artifacts to:        %s", ARTIFACTS_DIR)
    log.info("\nDataset Statistics:")
    for k, v in stats.items():
        log.info("  %-40s %s", k + ":", v)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def preprocess() -> None:
    log.info("=" * 60)
    log.info("Memory Illusion Lab — Data Preprocessing Pipeline")
    log.info("=" * 60)

    # Step 1: Load raw files
    dfs = load_raw_data()

    # Step 2: Build feature table
    # Rebuild wordlist_map here for saving
    wordlist_map: dict[str, list[str]] = {}
    for lure, grp in dfs["wordlists"].groupby("lure"):
        ordered = grp.sort_values("position_in_list")["answer"].tolist()
        wordlist_map[lure] = ordered

    df_features = build_participant_lure_features(
        lure_df=dfs["lure"],
        studied_df=dfs["studied"],
        wordlists_df=dfs["wordlists"],
        presentation_df=dfs["presentation"],
    )

    # Step 3: Participant-level split
    df_train, df_val, df_test = participant_split(df_features)

    # Step 4: Save everything
    save_processed(
        df_all=df_features,
        df_train=df_train,
        df_val=df_val,
        df_test=df_test,
        wordlists_df=dfs["wordlists"],
        wordlist_map=wordlist_map,
    )

    log.info("\n✓ Preprocessing complete. Run EDA next:")
    log.info("  python ml/preprocessing/eda.py")


if __name__ == "__main__":
    preprocess()
