# Dataset Instructions — Memory Illusion Lab

## Source

**OSF Project**: https://osf.io/p5jrh/

**Paper**: Mak, M. H. C. (2024). Data from "A Registered Report Testing the Effect of Sleep on DRM False Memory: Greater Lure and Veridical Recall but Fewer Intrusions After Sleep". *Journal of Open Psychology Data*, 12(1), 6. https://doi.org/10.5334/jopd.98

**Original Registered Report**: https://royalsocietypublishing.org/doi/10.1098/rsos.220595

**License**: CC Attribution 4.0

---

## Dataset Description

This dataset investigates how sleep affects false memories using the Deese-Roediger-McDermott (DRM) paradigm.

**534 young adults** studied lists of semantically associated words (e.g., *hospital, nurse*) and then completed free recall either:
- Shortly after encoding (**immediate** condition)  
- **12 hours** after encoding (delayed condition, with or without sleep between study and test)

Conditions are encoded in `Experiment.ID` / `Delay` / `Test.Time` columns.

---

## Files to Download

All files should be placed in `ml/data/raw/`. They are available directly at the OSF download links below.

### 1. Study Phase Data (`1. Study phase data/`)

| File | Download URL | Description |
|------|-------------|-------------|
| `Order_of_Presentation.csv` | https://osf.io/download/vsc34/ | Trial-by-trial word presentation order per participant |
| `DRMwordlists_used.csv` | https://osf.io/download/g978x/ | The DRM word lists: studied words and their critical lures |

### 2. Recall Data (`2. Recall data/`)

| File | Download URL | Description |
|------|-------------|-------------|
| `full.csv` | https://osf.io/download/tjfgn/ | All participant recall responses with lure/studied labels |
| `lure_final.csv` | https://osf.io/download/9rdn3/ | Per-participant per-lure recall outcome (binary) |
| `studied_final.csv` | https://osf.io/download/e825h/ | Per-participant per-studied-word recall outcome (binary) |

---

## Actual Column Names (Verified from Files)

### `DRMwordlists_used.csv`
| Column | Description |
|--------|-------------|
| `answer` | A studied word associated with the critical lure |
| `lure` | The critical lure word (not presented to participants) |
| `position_in_list` | Position of the studied word in the presentation list (1–8) |

### `Order_of_Presentation.csv`
| Column | Description |
|--------|-------------|
| `Experiment ID` | Condition code (e.g., `delay_PM`, `nodelay_AM`) |
| `Participant Private ID` | Anonymous participant identifier |
| `Task Name` | Always `Encoding task` |
| `Trial Number` | Sequential trial number |
| `unpresented_lure` | The critical lure for this word's list |
| `word` | The studied word presented on this trial |

### `full.csv` (Primary analysis file)
| Column | Description |
|--------|-------------|
| `order` | Response order |
| `Experiment.ID` | Condition code (e.g., `delay_AM`) |
| `Participant.Private.ID` | Anonymous participant identifier |
| `Participant.Browser` | Browser info |
| `Participant.Monitor.Size` | Monitor resolution |
| `Participant.Viewport.Size` | Viewport resolution |
| `order_of_response` | Order in which participant typed this response (r1, r2, ...) |
| `response` | The normalised recall response (lowercase) |
| `lure_recalled` | **1** if this response is a critical lure, **0** otherwise |
| `studied_recalled` | **1** if this response is a studied word, **0** otherwise |
| `all` | 1 if response is any valid word (lure or studied) |
| `intrusion` | **1** if this response is an intrusion (not a studied word or lure) |
| `spelling` | Spelling note (if response was a misspelling) |
| `duplicated` | **1** if this is a duplicate response |
| `original_response` | Raw participant response (original spelling) |

### `lure_final.csv`
| Column | Description |
|--------|-------------|
| `order` | List order for this participant |
| `Delay` | Condition: `delay` or `nodelay` |
| `Test.Time` | Time of test: `AM` or `PM` |
| `Participant.Private.ID` | Anonymous participant identifier |
| `lure_word` | The critical lure for this list |
| `original_response` | Participant's original spelling if recalled, `NA` if not |
| `lure_recalled` | **1** if the participant recalled the lure, **0** otherwise |

### `studied_final.csv`
| Column | Description |
|--------|-------------|
| `order` | List order for this participant |
| `Delay` | Condition: `delay` or `nodelay` |
| `Test.Time` | Time of test: `AM` or `PM` |
| `Participant.Private.ID` | Anonymous participant identifier |
| `studied_word` | A studied word from the list |
| `original_response` | Participant's original spelling if recalled, `NA` if not |
| `studied_recalled` | **1** if the participant recalled this word, **0** otherwise |

---

## Experimental Conditions

The `Experiment.ID` / `Delay` / `Test.Time` columns together encode the conditions:

| Delay | Test.Time | Meaning |
|-------|-----------|---------|
| `nodelay` | `AM` | Studied in AM, recalled shortly after (immediate) |
| `nodelay` | `PM` | Studied in PM, recalled shortly after (immediate) |
| `delay` | `AM` | Studied in PM, recalled AM (12h later, includes sleep) |
| `delay` | `PM` | Studied in AM, recalled PM (12h later, wake period) |

---

## Automated Download

Run from the project root:

```bash
cd ml/data/raw
# Recall data
curl -L "https://osf.io/download/tjfgn/" -o full.csv
curl -L "https://osf.io/download/9rdn3/" -o lure_final.csv
curl -L "https://osf.io/download/e825h/" -o studied_final.csv
# Study phase data
curl -L "https://osf.io/download/vsc34/" -o Order_of_Presentation.csv
curl -L "https://osf.io/download/g978x/" -o DRMwordlists_used.csv
```

Or using the provided script:
```bash
python ml/preprocessing/download_data.py
```

---

## Citation

If you use this dataset, please cite:

> Mak, M. H. C. (2024). Data from "A Registered Report Testing the Effect of Sleep on DRM False Memory: Greater Lure and Veridical Recall but Fewer Intrusions After Sleep". *Journal of Open Psychology Data*, 12(1), 6. DOI: 10.5334/jopd.98

Also cite the original registered report:

> Mak, M. H. C., et al. (2024). A registered report testing the effect of sleep on DRM false memory: Greater lure and veridical recall but fewer intrusions after sleep. *Royal Society Open Science*. DOI: 10.1098/rsos.220595
