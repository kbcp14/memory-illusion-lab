# Memory Illusion Lab — Model Evaluation Report

## Methodology

Three models were trained and evaluated on held-out **test participants**.
Participants were split at the participant level (GroupShuffleSplit) to
prevent data leakage. No test data was used for hyperparameter tuning.

**Class imbalance**: 12.9% false recall rate (6.74:1 ratio).
All models use class weighting to handle this imbalance.

**Two prediction settings**:
- **Pre-recall (Model A)**: features available before the recall test
- **Post-recall (Model B)**: adds studied_recall_rate (derived from responses)

---

## Test Set Results

### Pre-Recall Prediction (Model A)

| Model | ROC-AUC | PR-AUC | F1 | Accuracy | Precision | Recall |
|-------|---------|--------|-----|----------|-----------|--------|
| Random Forest | 0.5913 | 0.1685 | 0.2270 | 0.4845 | 0.1374 | 0.6512 |
| Feedforward NN | 0.5156 | 0.1192 | 0.2058 | 0.2541 | 0.0000 | 0.0000 |
| GRU | 0.6104 | 0.1798 | 0.2377 | 0.5926 | 0.0000 | 0.0000 |

### Post-Recall Analysis (Model B)

| Model | ROC-AUC | PR-AUC | F1 | Accuracy | Precision | Recall |
|-------|---------|--------|-----|----------|-----------|--------|
| Random Forest | 0.8454 | 0.3788 | 0.4560 | 0.7743 | 0.3167 | 0.8140 |
| Feedforward NN | 0.8143 | 0.2802 | 0.4399 | 0.7797 | 0.0000 | 0.0000 |

---

## Model Comparison and Interpretation

### Why these metrics matter for DRM false memory prediction

- **ROC-AUC** measures discrimination ability regardless of threshold.
  Values >0.6 on this severely imbalanced dataset are meaningful.
- **PR-AUC** is more informative than ROC-AUC under class imbalance.
  A baseline classifier scores PR-AUC ≈ 0.129 (class frequency).
- **F1** balances precision and recall at the chosen threshold.
- **Recall** (sensitivity for false recall) matters most for the research
  question: can we detect which participants will form false memories?

### Random Forest

The Random Forest is the most interpretable model. It shows feature
importance directly, revealing which experimental conditions (sleep vs.
wake) and word-list properties most predict false recall.
With `class_weight='balanced'`, it handles the 6.74:1 imbalance.

### Feedforward Neural Network

The FFNN treats features as a flat vector. It captures non-linear
interactions between features (e.g., sleep × recall_rate) but cannot
model word presentation order. Performance is expected to be similar
to RF on tabular features.

### GRU (Primary Deep Learning Model)

The GRU processes the word sequence [w1, w2, ..., w8] in order,
learning which word combinations and positions most activate the
critical lure concept. This matches the theoretical mechanism of
DRM false memory: sequential semantic activation.

**Important limitation**: with only 9,760 training samples (488 × 20),
the GRU may underfit compared to RF. Deep learning generally requires
more data to outperform tree-based methods on tabular/small datasets.
If the GRU does not outperform RF, this is an honest finding — not a
failure of the approach.

### Pre-recall vs. Post-recall

Post-recall models include `studied_recall_rate` — the fraction of
studied words the participant recalled. This is a strong predictor
(higher veridical recall → more semantic activation → more false recall).
The improvement from pre to post-recall demonstrates that individual
differences in memory ability are predictive of false memory formation.

### Does GRU add value over baseline?

The GRU is appropriate for this problem *theoretically* (sequential
semantic activation), but the dataset size limits its advantage.
The honest answer depends on the actual numbers above. If RF achieves
comparable ROC-AUC with interpretable features, it should be preferred
for practical use. The GRU is valuable for demonstrating the sequential
processing hypothesis, even if numerical superiority is modest.

---

## Limitations

1. **Small N**: 488 participants × 20 lists = 9,760 samples. Deep learning
   is at a disadvantage vs. RF at this scale.
2. **Fixed word lists**: All participants studied the same 20 lists.
   The model cannot generalise to unseen DRM lists without retraining.
3. **No participant-level features**: Individual differences (age, sleep
   quality, vocabulary) are not modelled.
4. **Online data**: Self-reported recall may be noisier than lab conditions.
5. **Binary classification**: False recall is binary here; probability
   calibration was not performed.

---

## Reproducibility

```bash
# From project root:
python ml/training/train_random_forest.py
python ml/training/train_feedforward.py
python ml/training/train_gru.py
python ml/evaluation/evaluate_models.py
```

Random seed: 42. All models use the same participant-level splits.