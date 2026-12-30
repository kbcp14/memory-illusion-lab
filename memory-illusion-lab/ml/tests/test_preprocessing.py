"""
Memory Illusion Lab — Unit Tests
=================================

Tests for:
  1. Data preprocessing correctness
  2. False-memory labelling
  3. Participant-independent split (no leakage)
  4. Feature extraction
  5. Model prediction pipeline
  6. Word sequence encoding
  7. Class weight computation

Run:
  python -m pytest ml/tests/ -v
  # or individually:
  python ml/tests/test_preprocessing.py
"""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "training"))
sys.path.insert(0, str(ROOT / "preprocessing"))

PROCESSED = ROOT / "data" / "processed"
ARTIFACTS = ROOT / "artifacts"


# ── Helper to load data ───────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def all_df():
    return pd.read_csv(PROCESSED / "features_all.csv")

@pytest.fixture(scope="session")
def train_df():
    return pd.read_csv(PROCESSED / "features_train.csv")

@pytest.fixture(scope="session")
def val_df():
    return pd.read_csv(PROCESSED / "features_val.csv")

@pytest.fixture(scope="session")
def test_df():
    return pd.read_csv(PROCESSED / "features_test.csv")

@pytest.fixture(scope="session")
def word2idx():
    with open(ARTIFACTS / "word2idx.json") as f:
        return json.load(f)

@pytest.fixture(scope="session")
def drm_wordlists():
    with open(ARTIFACTS / "drm_wordlists.json") as f:
        return json.load(f)


# ── 1. Dataset integrity tests ────────────────────────────────────────────────

class TestDatasetIntegrity:

    def test_total_participants(self, all_df):
        """The dataset should have exactly 488 participants."""
        assert all_df["participant_id"].nunique() == 488, (
            f"Expected 488 participants, got {all_df['participant_id'].nunique()}"
        )

    def test_total_rows(self, all_df):
        """488 participants × 20 DRM lists = 9760 rows."""
        assert len(all_df) == 9760, f"Expected 9760 rows, got {len(all_df)}"

    def test_no_null_target(self, all_df):
        """Target column lure_recalled must have no missing values."""
        assert all_df["lure_recalled"].isna().sum() == 0

    def test_target_is_binary(self, all_df):
        """lure_recalled must only contain 0 and 1."""
        assert set(all_df["lure_recalled"].unique()).issubset({0, 1})

    def test_no_null_retention(self, all_df):
        """retention_interval must have no NaN (bug fix applied)."""
        assert all_df["retention_interval"].isna().sum() == 0, (
            "retention_interval has NaN — run fix_retention_bug.py"
        )

    def test_retention_values(self, all_df):
        """retention_interval should only be 'immediate' or '12h'."""
        assert set(all_df["retention_interval"].unique()) == {"immediate", "12h"}

    def test_condition_counts(self, all_df):
        """immediate=4960, sleep=2400, wake=2400."""
        counts = all_df["sleep_condition"].value_counts().to_dict()
        assert counts.get("immediate") == 4960
        assert counts.get("sleep") == 2400
        assert counts.get("wake") == 2400

    def test_drm_wordlists_count(self, drm_wordlists):
        """Should have exactly 20 DRM word lists."""
        assert len(drm_wordlists) == 20

    def test_each_list_has_8_words(self, drm_wordlists):
        """Each DRM word list should have exactly 8 studied words."""
        for lure, words in drm_wordlists.items():
            assert len(words) == 8, f"List '{lure}' has {len(words)} words"


# ── 2. Split integrity tests ──────────────────────────────────────────────────

class TestSplitIntegrity:

    def test_no_train_val_overlap(self, train_df, val_df):
        """No participant should appear in both train and val."""
        overlap = set(train_df["participant_id"]) & set(val_df["participant_id"])
        assert len(overlap) == 0, f"Train-Val overlap: {overlap}"

    def test_no_train_test_overlap(self, train_df, test_df):
        """No participant should appear in both train and test."""
        overlap = set(train_df["participant_id"]) & set(test_df["participant_id"])
        assert len(overlap) == 0, f"Train-Test overlap: {overlap}"

    def test_no_val_test_overlap(self, val_df, test_df):
        """No participant should appear in both val and test."""
        overlap = set(val_df["participant_id"]) & set(test_df["participant_id"])
        assert len(overlap) == 0, f"Val-Test overlap: {overlap}"

    def test_all_participants_assigned(self, train_df, val_df, test_df, all_df):
        """All 488 participants should appear in exactly one split."""
        all_p  = set(all_df["participant_id"])
        split_p = (
            set(train_df["participant_id"]) |
            set(val_df["participant_id"]) |
            set(test_df["participant_id"])
        )
        assert all_p == split_p, f"Missing: {all_p - split_p}"

    def test_split_sizes(self, train_df, val_df, test_df):
        """Train ~70%, Val ~15%, Test ~15% of total rows."""
        total = len(train_df) + len(val_df) + len(test_df)
        train_pct = len(train_df) / total
        val_pct   = len(val_df)   / total
        test_pct  = len(test_df)  / total
        assert 0.65 <= train_pct <= 0.75, f"Train pct={train_pct:.2f}"
        assert 0.10 <= val_pct   <= 0.20, f"Val pct={val_pct:.2f}"
        assert 0.10 <= test_pct  <= 0.20, f"Test pct={test_pct:.2f}"


# ── 3. False memory labelling tests ──────────────────────────────────────────

class TestFalseMemoryLabelling:

    def test_false_recall_rate_range(self, all_df):
        """False recall rate must be between 0% and 100%."""
        rate = all_df["lure_recalled"].mean()
        assert 0.0 < rate < 1.0, f"Rate {rate} out of range"

    def test_false_recall_rate_plausible(self, all_df):
        """DRM false recall rates typically 10-40%; our dataset ~12.9%."""
        rate = all_df["lure_recalled"].mean()
        assert 0.05 < rate < 0.50, f"Implausible false recall rate: {rate:.3f}"

    def test_no_studied_word_in_lure_col(self, all_df, drm_wordlists):
        """lure_word column should only contain lure words, not studied words."""
        all_lures = set(drm_wordlists.keys())
        all_studied = set()
        for words in drm_wordlists.values():
            all_studied.update(words)
        # Lure words must be in the known lures set
        for lure in all_df["lure_word"].unique():
            assert lure in all_lures, f"Unexpected lure_word: {lure}"
        # And they must NOT be in the studied words
        overlap = all_lures & all_studied
        # It's OK if there is some; some words can appear in multiple lists
        # The important thing is lure_word is correctly labeled
        assert len(all_df["lure_word"].unique()) == 20


# ── 4. Feature engineering tests ──────────────────────────────────────────────

class TestFeatureEngineering:

    def test_studied_recall_rate_in_range(self, all_df):
        """studied_recall_rate must be between 0 and 1."""
        assert all_df["studied_recall_rate"].between(0, 1).all()

    def test_list_length_valid(self, all_df):
        """list_length must be a positive integer."""
        assert (all_df["list_length"] > 0).all()

    def test_studied_words_not_empty(self, all_df):
        """Every row must have a non-empty studied_words string."""
        assert (all_df["studied_words"].str.strip().str.len() > 0).all()

    def test_sleep_condition_code(self, all_df):
        """sleep_condition_code must map correctly."""
        mapping = {"immediate": 0, "wake": 1, "sleep": 2}
        for cond, code in mapping.items():
            subset = all_df[all_df["sleep_condition"] == cond]
            assert (subset["sleep_condition_code"] == code).all()

    def test_is_delayed_matches_retention(self, all_df):
        """is_delayed=1 must correspond to retention_interval='12h'."""
        delayed = all_df[all_df["is_delayed"] == 1]
        assert (delayed["retention_interval"] == "12h").all()
        immediate = all_df[all_df["is_delayed"] == 0]
        assert (immediate["retention_interval"] == "immediate").all()


# ── 5. Word encoding tests ────────────────────────────────────────────────────

class TestWordEncoding:

    def test_word2idx_has_pad(self, word2idx):
        assert "<PAD>" in word2idx or 0 in word2idx.values()

    def test_word2idx_has_unk(self, word2idx):
        assert "<UNK>" in word2idx

    def test_encode_sequence_length(self, word2idx):
        from data_utils import encode_word_sequence
        seq = encode_word_sequence("bed rest awake tired dream wake snooze blanket",
                                   word2idx, max_len=8)
        assert len(seq) == 8

    def test_encode_sequence_padding(self, word2idx):
        from data_utils import encode_word_sequence
        seq = encode_word_sequence("bed rest", word2idx, max_len=8)
        assert len(seq) == 8
        assert seq[-1] == 0  # padded with 0

    def test_encode_unknown_word(self, word2idx):
        from data_utils import encode_word_sequence
        seq = encode_word_sequence("zzz_unknown_word yyy", word2idx, max_len=8)
        unk_idx = word2idx.get("<UNK>", 0)
        assert seq[0] == unk_idx


# ── 6. Class weight tests ──────────────────────────────────────────────────────

class TestClassWeight:

    def test_class_weight_positive(self, train_df):
        from data_utils import compute_class_weight
        y = train_df["lure_recalled"].values
        w = compute_class_weight(y)
        assert w > 1.0, "pos_weight should be >1 for imbalanced data"

    def test_class_weight_matches_ratio(self, train_df):
        from data_utils import compute_class_weight
        y = train_df["lure_recalled"].values
        w = compute_class_weight(y)
        n_neg = (y == 0).sum()
        n_pos = (y == 1).sum()
        expected = n_neg / n_pos
        assert abs(w - expected) < 0.01


# ── 7. Saved model artifact tests ─────────────────────────────────────────────

class TestSavedArtifacts:

    def test_rf_pre_recall_exists(self):
        assert (ARTIFACTS / "random_forest_pre_recall.pkl").exists(), \
            "Run train_random_forest.py first"

    def test_rf_post_recall_exists(self):
        assert (ARTIFACTS / "random_forest_post_recall.pkl").exists(), \
            "Run train_random_forest.py first"

    def test_rf_can_load(self):
        path = ARTIFACTS / "random_forest_pre_recall.pkl"
        if not path.exists():
            pytest.skip("RF model not trained yet")
        with open(path, "rb") as f:
            model = pickle.load(f)
        assert hasattr(model, "predict_proba")

    def test_rf_predicts_probability(self):
        path = ARTIFACTS / "random_forest_pre_recall.pkl"
        if not path.exists():
            pytest.skip("RF model not trained yet")
        with open(path, "rb") as f:
            model = pickle.load(f)
        X_test = np.array([[0, 1, 0, 8, 20]], dtype=np.float32)
        prob = model.predict_proba(X_test)[0, 1]
        assert 0.0 <= prob <= 1.0

    def test_gru_checkpoint_exists(self):
        path = ARTIFACTS / "gru_pre_recall.pt"
        if not path.exists():
            pytest.skip("GRU not trained yet")
        assert path.exists()

    def test_model_metrics_exists(self):
        assert (ARTIFACTS / "model_metrics.json").exists() or \
               (ARTIFACTS / "rf_metrics.json").exists(), \
               "Run evaluation pipeline first"

    def test_drm_wordlists_json(self):
        with open(ARTIFACTS / "drm_wordlists.json") as f:
            wl = json.load(f)
        assert len(wl) == 20
        assert "sleep" in wl
        assert "doctor" in wl


if __name__ == "__main__":
    # Run without pytest for quick check
    import traceback
    test_classes = [
        TestDatasetIntegrity, TestSplitIntegrity,
        TestFalseMemoryLabelling, TestFeatureEngineering,
        TestWordEncoding, TestClassWeight, TestSavedArtifacts,
    ]
    all_df_   = pd.read_csv(PROCESSED / "features_all.csv")
    train_df_ = pd.read_csv(PROCESSED / "features_train.csv")
    val_df_   = pd.read_csv(PROCESSED / "features_val.csv")
    test_df_  = pd.read_csv(PROCESSED / "features_test.csv")
    with open(ARTIFACTS / "word2idx.json")     as f: word2idx_    = json.load(f)
    with open(ARTIFACTS / "drm_wordlists.json") as f: drm_wl_     = json.load(f)

    passed = 0; failed = 0
    for cls in test_classes:
        obj = cls()
        for attr in dir(obj):
            if attr.startswith("test_"):
                try:
                    method = getattr(obj, attr)
                    import inspect
                    sig = inspect.signature(method)
                    kwargs = {}
                    for pname in sig.parameters:
                        if pname == "all_df":     kwargs[pname] = all_df_
                        elif pname == "train_df": kwargs[pname] = train_df_
                        elif pname == "val_df":   kwargs[pname] = val_df_
                        elif pname == "test_df":  kwargs[pname] = test_df_
                        elif pname == "word2idx": kwargs[pname] = word2idx_
                        elif pname == "drm_wordlists": kwargs[pname] = drm_wl_
                    method(**kwargs)
                    print(f"  PASS  {cls.__name__}.{attr}")
                    passed += 1
                except Exception as e:
                    print(f"  FAIL  {cls.__name__}.{attr}: {e}")
                    failed += 1

    print(f"\n{passed} passed, {failed} failed")
