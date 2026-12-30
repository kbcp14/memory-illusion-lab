# Dataset Documentation

## Study: Effect of Sleep on DRM False Memory

### Citation

> Mak, M. H. C. (2024). Data from "A Registered Report Testing the Effect of Sleep on DRM False Memory: Greater Lure and Veridical Recall but Fewer Intrusions After Sleep." *Journal of Open Psychology Data*, 12(1), 6. DOI: [10.5334/jopd.98](https://doi.org/10.5334/jopd.98)

> Mak, M. H. C., et al. (2024). A registered report testing the effect of sleep on DRM false memory. *Royal Society Open Science*. DOI: [10.1098/rsos.220595](https://royalsocietypublishing.org/doi/10.1098/rsos.220595)

---

## Overview

This dataset investigates how **sleep** affects **false memory** formation using the Deese-Roediger-McDermott (DRM) paradigm.

**534 young adults** studied lists of semantically associated words and later completed a free recall test, either immediately or 12 hours later (with or without an intervening sleep period).

The dataset was collected **online** and includes raw recall responses with original participant spelling, recall order, and demographic information.

---

## The DRM Paradigm

### What is the DRM paradigm?

The DRM (Deese-Roediger-McDermott) paradigm is an established experimental method for inducing false memories.

**Procedure:**
1. Participants study a list of semantically related words (e.g., *mad, fear, hate, rage, temper, fury, ire, wrath*).
2. The list is thematically organised around a central concept — the **critical lure** — that is *never presented* (e.g., *anger*).
3. During later free recall, participants often report the critical lure as if they had studied it.

**Why does this happen?**
Semantic activation theory suggests that encountering many words associated with *anger* activates the concept of *anger* itself in long-term memory. When participants attempt to recall the list, this semantic activation creates a false sense of familiarity for *anger*, leading to false recall.

### Example from this dataset

| Studied words | Critical lure (never presented) |
|--------------|--------------------------------|
| mad, fear, hate, rage, temper, fury, ire, wrath | **anger** |
| table, sit, legs, seat, couch, desk, recliner, sofa | **chair** |
| nurse, sick, lawyer, medicine, health, hospital, dentist, physician | **doctor** |
| hot, snow, warm, winter, ice, wet, frigid, chilly | **cold** |

---

## Experimental Design

### Participants
- 534 young adults (online study)
- 488 included in confirmatory analyses (exclusions due to data quality)

### Conditions

| Code | Delay | Test time | Meaning |
|------|-------|-----------|---------|
| `nodelay_AM` | Immediate | Morning | Studied and recalled in AM |
| `nodelay_PM` | Immediate | Afternoon | Studied and recalled in PM |
| `delay_AM` | 12 hours | Morning | Studied in PM, slept, recalled in AM (**Sleep** condition) |
| `delay_PM` | 12 hours | Afternoon | Studied in AM, stayed awake, recalled in PM (**Wake** condition) |

### Critical Manipulation
- **Sleep group** (delay_AM): sleep between encoding and retrieval → tests whether sleep enhances or reduces false memory
- **Wake group** (delay_PM): wakefulness between encoding and retrieval → comparison condition
- **Immediate groups** (nodelay): no delay, baseline recall

---

## Files and Columns (Verified)

### `DRMwordlists_used.csv` (the stimulus lists)

| Column | Type | Description |
|--------|------|-------------|
| `answer` | string | A studied word (associate of the lure) |
| `lure` | string | The critical lure word (never presented) |
| `position_in_list` | integer | Presentation position (1 = first) |

**20 DRM lists** × 8 studied words each = 160 stimulus words + 20 critical lures.

### `Order_of_Presentation.csv` (encoding phase)

| Column | Type | Description |
|--------|------|-------------|
| `Experiment ID` | string | Condition code (e.g., `delay_PM`) |
| `Participant Private ID` | integer | Anonymous participant identifier |
| `Task Name` | string | Always "Encoding task" |
| `Trial Number` | integer | Sequential position in the entire study phase |
| `unpresented_lure` | string | The critical lure for the word on this trial |
| `word` | string | The word presented on this trial |

### `full.csv` (all recall responses)

| Column | Type | Description |
|--------|------|-------------|
| `order` | integer | Row index |
| `Experiment.ID` | string | Condition code |
| `Participant.Private.ID` | integer | Anonymous participant identifier |
| `Participant.Browser` | string | Browser used (privacy info) |
| `Participant.Monitor.Size` | string | Screen resolution |
| `Participant.Viewport.Size` | string | Viewport size |
| `order_of_response` | string | Order of this response (r1, r2, ...) |
| `response` | string | Normalised recall response |
| `lure_recalled` | binary | **1** = this response is a critical lure |
| `studied_recalled` | binary | **1** = this response is a studied word |
| `all` | binary | 1 = any valid word (lure or studied) |
| `intrusion` | binary | **1** = not a studied word or lure (random intrusion) |
| `spelling` | string | Spelling note if applicable |
| `duplicated` | binary | 1 = duplicate response |
| `original_response` | string | Raw participant input (original spelling) |

### `lure_final.csv` (critical lure recall, one row per participant per lure)

| Column | Type | Description |
|--------|------|-------------|
| `order` | integer | List index for this participant |
| `Delay` | string | `delay` or `nodelay` |
| `Test.Time` | string | `AM` or `PM` |
| `Participant.Private.ID` | integer | Anonymous participant identifier |
| `lure_word` | string | The critical lure for this list |
| `original_response` | string | Participant's response if recalled, `NA` if not |
| `lure_recalled` | binary | **1** = participant falsely recalled this lure |

### `studied_final.csv` (studied word recall, one row per participant per studied word)

| Column | Type | Description |
|--------|------|-------------|
| `order` | integer | Word index for this participant |
| `Delay` | string | `delay` or `nodelay` |
| `Test.Time` | string | `AM` or `PM` |
| `Participant.Private.ID` | integer | Anonymous participant identifier |
| `studied_word` | string | The studied word |
| `original_response` | string | Participant's response if recalled, `NA` if not |
| `studied_recalled` | binary | **1** = participant correctly recalled this word |

---

## Target Variable for ML

The primary prediction target is **`lure_recalled`** from `lure_final.csv`.

**Binary classification**: predict whether a participant will falsely recall the critical lure (1 = false recall, 0 = no false recall).

This is derived directly from participant responses — a 1 indicates the participant produced the critical lure word during free recall, even though it was never presented during the study phase.

---

## False Recall vs. Intrusion vs. Correct Recall

This distinction is critical:

| Response type | Definition | Column |
|--------------|------------|--------|
| **Correct recall** | Participant recalled a word from the study list | `studied_recalled = 1` |
| **False recall (lure)** | Participant recalled the critical lure (never presented) | `lure_recalled = 1` |
| **Intrusion** | Participant recalled a word not in the list and not the lure | `intrusion = 1` |
| **Omission** | Participant did not recall a studied word | `studied_recalled = 0` |

---

## Preprocessing Transformations

The following transformations are applied by `ml/preprocessing/preprocess.py`:

1. **Condition parsing**: `Experiment.ID` split into `retention_interval` (immediate/12h) and `sleep_condition` (immediate/wake/sleep)
2. **Participant-level aggregation**: One feature row per (participant, lure_word) pair
3. **Studied recall rate**: Fraction of studied words from the same list that the participant recalled
4. **Serial position effect**: Mean trial number of correctly recalled studied words per list
5. **Missing value imputation**: Column medians used for numeric features
6. **Vocabulary building**: All unique words from DRM lists indexed as word2idx
7. **Participant-independent split**: GroupShuffleSplit prevents participant leakage (70/15/15)

---

## Limitations

1. **Online collection**: Data was collected online, not in a controlled lab setting.
2. **Self-reported**: Recall was typed by participants; normalisations were applied.
3. **English only**: Word lists are English; results may not generalise cross-linguistically.
4. **Small vocabulary**: Only 20 DRM lists × 8 words, limiting embedding training.
5. **Dataset size**: ~534 participants × 20 lists = ~9,760 (participant, lure) pairs; small for deep learning.
6. **GRU limitations**: The GRU model learns from fixed 8-word sequences; real-world sequences vary.
7. **No causal inference**: Correlations between features and false recall do not imply causation.

---

## Ethical Considerations

- All data is anonymised (Participant Private IDs are integers, no names or emails)
- Data collected with participant consent per the original registered report
- Dataset licensed under CC Attribution 4.0
- This project uses the data for educational/research purposes only
