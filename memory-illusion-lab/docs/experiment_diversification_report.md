# Memory Illusion Lab — Experiment Diversification & Visual Memory Redesign Report

**Date:** November 22, 2026  
**Status:** Completed & Validated  
**Frontend Production Build:** 12/12 routes compiled cleanly (0 errors, 0 warnings)  
**Backend Integration Tests:** 55/55 passed (100%)  

---

## 1. Executive Summary

The **Memory Illusion Lab** platform has been transformed from three homogeneous word-list tests into three genuinely distinct cognitive psychology paradigms. Each experiment tests a fundamentally different cognitive architecture, employs unique visual and tactile interactions, applies independent behavioral or neural scoring, and presents targeted scientific explanations grounded in empirical literature:

1. **Experiment 1 — Verbal False Memory Test (`/experiments/word-association`)**:  
   *Paradigm:* Deese–Roediger–McDermott (DRM) associative free recall.  
   *Interaction:* Rapid serial visual presentation (1.8s/word) &rarr; free-recall text input.  
   *Scoring & ML:* Exact match vs. critical lure detection vs. extraneous intrusions + live pre-recall GRU deep learning inference.

2. **Experiment 2 — Visual Recognition Memory Test (`/experiments/visual-memory`)**:  
   *Paradigm:* Perceptual recognition memory & Signal Detection Theory (SDT).  
   *Interaction:* 20s examination of a 15-item gallery of actual pictorial objects &rarr; recognition decision test against 10 novel distractor foils.  
   *Scoring & Science:* Empirical SDT sensitivity ($d'$) with Hautus (1995) extreme-rate correction, response criterion ($c$), picture superiority effect (Paivio, 1971), and dual-process familiarity vs. recollection (Yonelinas, 2002). Strictly decoupled from the DRM word-based GRU.

3. **Experiment 3 — Spatial Memory & Retention (`/experiments/memory-delay`)**:  
   *Paradigm:* Visuospatial coordinate binding & working-memory rehearsal suppression.  
   *Interaction:* 20s memorization of 8 objects on a 4 &times; 4 coordinate grid &rarr; 15-second active arithmetic distraction challenge &rarr; interactive click-to-place board reconstruction.  
   *Scoring & Science:* Coordinate accuracy %, mean Euclidean displacement error, Baddeley's visuospatial sketchpad, Brown-Peterson rehearsal decay, and hippocampal place/grid cell mapping. Explicitly acknowledges that 15s distraction measures working memory decay and does not simulate 12h biological sleep consolidation.

---

## 2. Image Asset Management & Manifest

All visual assets were created as local, self-contained vector SVGs stored directly in the repository to guarantee:
- Zero external HTTP dependencies (never broken, 404, or rate-limited).
- Crisp vector rendering across high-DPI and mobile displays.
- Neutral `#F8FAFC` backgrounds, standardized `120x120` viewBoxes, and no text printed inside illustrations.
- Complete licensing compliance and offline resilience.

### Directory Structure:
- `frontend/public/images/visual-memory/`: 44 vector illustrations covering target items (`apple`, `bicycle`, `bridge`, `camera`, `candle`, `door`, `fish`, `guitar`, `hammer`, `house`, `lamp`, `map`, `moon`, `pen`, `phone`, `piano`, `ship`, `star`, `table`, `tree`, `chair`, `umbrella`) and distractor foils (`balloon`, `boot`, `bucket`, `clock`, `cloud`, `coin`, `comb`, `crown`, `cup`, `egg`, `fan`, `flag`, `glass`, `globe`, `key`, `knife`, `ladder`, `leaf`, `lens`, `mirror`, `book`, `bell`).
- `frontend/public/images/spatial-memory/`: 8 distinct spatial tokens used for 4 &times; 4 coordinate binding (`apple`, `key`, `clock`, `book`, `bell`, `star`, `cup`, `lamp`).
- `frontend/src/data/visualMemoryManifest.ts`: Image manifest mapping IDs, categories, asset paths, and target/distractor pool classification.
- `frontend/src/data/spatialMemoryManifest.ts`: Coordinate token manifest mapping object IDs, names, and color signatures.

---

## 3. Signal Detection Theory Implementation

Visual recognition scores are computed using standard Signal Detection Theory:
- **Hits ($H$):** Studied targets correctly recognized.
- **Misses ($M$):** Studied targets forgotten (false negatives).
- **False Alarms ($FA$):** Distractor foils mistakenly endorsed as previously seen (false positives).
- **Correct Rejections ($CR$):** Distractor foils correctly identified as novel.

### Hautus (1995) Log-Linear Extreme-Rate Correction
To prevent infinite values when hit rate or false alarm rate equals 0 or 1, the Hautus $1/(2N)$ adjustment is applied:
$$HR_{adj} = \frac{H + 0.5}{N_{targets} + 1}, \quad FAR_{adj} = \frac{FA + 0.5}{N_{distractors} + 1}$$
$$d' = Z(HR_{adj}) - Z(FAR_{adj})$$
$$c = -0.5 \times [Z(HR_{adj}) + Z(FAR_{adj})]$$
Where $Z(p)$ is the inverse standard normal cumulative distribution function (probit function), computed via a rational Chebyshev approximation in `frontend/src/utils/signalDetection.ts`.

---

## 4. Spatial Memory Reconstruction Implementation

The spatial memory paradigm isolates item identity from spatial coordinate memory:
- **Encoding:** 8 objects placed randomly into distinct cells on a 16-cell grid (row 1..4, col 1..4).
- **Distraction Task:** 15 seconds of randomized arithmetic equations ($num_1 \pm num_2 = ?$) with active verification to suppress working-memory rehearsal.
- **Reconstruction Task:** Interactive tray & board where participants click objects from their bank and click grid cells to reconstruct the layout.
- **Metrics Evaluated:**
  - **Coordinate Accuracy:** Exact cell matches ($r_{placed} = r_{target}$ and $c_{placed} = c_{target}$).
  - **Object Identity Retention:** Placed items vs. omitted items regardless of location.
  - **Euclidean Displacement Error:** $\sqrt{(r_{target} - r_{placed})^2 + (c_{target} - c_{placed})^2}$.
- **Side-by-Side Visualizer:** Displays original target board directly beside user's reconstructed board with cell-by-cell status badges (Exact Match, Displaced, Omitted).

---

## 5. Preservation of Completed Phases & Research Validation

1. **DRM Experiment & GRU Isolation:**
   - The original DRM False Memory experiment (`/experiments/word-association`) remains completely intact.
   - The pre-recall GRU model inference is only executed for DRM word lists.
   - Visual Memory and Spatial Memory are strictly decoupled from the GRU.
2. **Backend Integrity:**
   - `backend/app/services/scoring_service.py` was extended with `score_spatial_memory` and backward-compatible coordinate parsing in `score_memory_delay`.
   - All 55/55 acceptance tests in `backend/tests/verify_acceptance.py` pass without failures.
3. **Frontend Production Build:**
   - `npm run build` completed cleanly across all 12 routes with 0 type errors and 0 lint warnings.
