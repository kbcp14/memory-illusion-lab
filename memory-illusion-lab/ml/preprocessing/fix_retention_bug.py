"""
Memory Illusion Lab — Fix retention_interval NaN Bug and Rebuild Processed Data
================================================================================

The bug: `retention_interval` is NaN for the 4,960 'immediate' rows.
Root cause: The lure_final.csv merge pipeline correctly sets sleep_condition='immediate'
and is_delayed=0, but retention_interval was not being saved with the NaN fix applied.
The `is_delayed` column is accurate, so we simply derive retention_interval from it.

This script patches all processed CSVs in-place and updates dataset_stats.json.
Raw data is NOT modified.
"""
import json
from pathlib import Path
import pandas as pd

PROCESSED = Path(r"C:\Users\spand\.gemini\antigravity\scratch\memory-illusion-lab\ml\data\processed")
ARTIFACTS = Path(r"C:\Users\spand\.gemini\antigravity\scratch\memory-illusion-lab\ml\artifacts")

def fix_df(df: pd.DataFrame) -> pd.DataFrame:
    """Fix retention_interval NaN: derive from is_delayed which is correct."""
    df = df.copy()
    df["retention_interval"] = df["is_delayed"].map({0: "immediate", 1: "12h"})
    return df

for fname in ["features_all.csv", "features_train.csv", "features_val.csv", "features_test.csv"]:
    path = PROCESSED / fname
    df = pd.read_csv(path)
    before = df["retention_interval"].isna().sum()
    df = fix_df(df)
    after = df["retention_interval"].isna().sum()
    df.to_csv(path, index=False)
    print(f"{fname}: fixed {before} NaN -> {after} NaN in retention_interval")
    print(f"  retention_interval distribution: {df['retention_interval'].value_counts().to_dict()}")

# Update dataset_stats.json with correct retention stats
df_all = pd.read_csv(PROCESSED / "features_all.csv")
stats_path = ARTIFACTS / "dataset_stats.json"
with open(stats_path) as f:
    stats = json.load(f)

stats["false_recall_rate_immediate"] = float(
    df_all[df_all["retention_interval"] == "immediate"]["lure_recalled"].mean()
)
stats["false_recall_rate_delayed"] = float(
    df_all[df_all["retention_interval"] == "12h"]["lure_recalled"].mean()
)
stats["conditions"] = {
    "immediate": int((df_all["retention_interval"] == "immediate").sum()),
    "delayed_12h": int((df_all["retention_interval"] == "12h").sum()),
}
with open(stats_path, "w") as f:
    json.dump(stats, f, indent=2)

print(f"\nUpdated dataset_stats.json")
print(f"  false_recall_rate_immediate: {stats['false_recall_rate_immediate']:.4f}")
print(f"  false_recall_rate_delayed:   {stats['false_recall_rate_delayed']:.4f}")
print(f"  conditions: {stats['conditions']}")
print("\nFix complete.")
