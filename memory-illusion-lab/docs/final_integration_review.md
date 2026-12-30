# Final Integration Review — Memory Illusion Lab

**Review date:** 2026-11-25  
**Scope:** Integration audit of False Memory, Visual Memory, and Spatial Memory experiments.  
**Test data:** A disposable SQLite database at `%LOCALAPPDATA%/Temp/memory-illusion-final-review.db`; no existing research database or dataset was used or modified.

## Executive assessment

The three experiment routes built successfully and completed end-to-end in a browser against the actual FastAPI backend and the isolated SQLite database. Session creation, stimuli retrieval, response submission, scoring, and results retrieval succeeded for each route. Spatial scoring remained separate from DRM word-recall scoring. Visual zero-selection submission also succeeded.

**Readiness: Ready for integration use with follow-up on legacy automated HTTP test harnesses.** The automated unit/acceptance suites and requested build/type checks pass. Two older HTTP-oriented scripts (`tests/test_fast.py` and `tests/smoke_test.py`) stalled at their TestClient setup in this environment after warning about deprecated `httpx`; their route assertions therefore remain unverified by those scripts. The browser E2E flows exercised the primary routes directly. Responsive breakpoints were inspected in source but not independently tested at multiple viewport sizes.

## Findings by severity

### Critical

None found.

### High

None found.

### Medium

- **Legacy HTTP test harnesses did not complete.** `backend/tests/test_fast.py` and `backend/tests/smoke_test.py` stalled at Starlette `TestClient` initialization after the installed environment warned that the current `httpx` integration is deprecated. No passing result is claimed for these scripts. The browser E2E tests and the service/acceptance tests below provide coverage, but the affected scripts should be repaired or replaced before relying on them in CI.
- **Responsive behavior is not viewport-verified.** All three pages expose responsive layout classes and the normal desktop browser view worked. This review did not execute a narrow/mobile viewport pass.

### Low

- `scoring_service.score_memory_delay` still contains a generic word-recall scoring helper and is exercised as a legacy utility by the backend script suite. The active `memory_delay` session service path uses spatial object-location scoring; acceptance checks and E2E confirm no DRM word-recall result is attached to spatial sessions. The unused legacy helper was left in place to avoid a broad cleanup outside the review scope.
- Pytest emitted environment deprecation warnings for `pytest-asyncio` fixture loop scope and the `anyio` `CallSpec2` alias. Tests passed; these warnings concern test dependencies/configuration.

## Experiment results

### False Memory — `/experiments/word-association`

- **Browser flow:** Instructions and condition selection loaded. A real backend session was created, the eight-word study sequence advanced at the displayed 1.8-second interval, then the free-recall response form accepted words and submitted successfully. Results were retrieved and rendered.
- **Stimuli and DRM logic:** The isolated session stored eight `studied_word` stimuli and one `critical_lure` marked not presented. The browser result listed the presented sequence, categorized a presented word as a correct recall, an actual session lure as a false recall, and an unrelated response as an intrusion. The counts and omissions matched the submitted responses.
- **GRU:** The API acceptance suite confirmed a GRU prediction for a word-association session, with the expected threshold/disclaimer. In the browser result, the estimate was explicitly described as based on the presented sequence and experimental condition, with participant recall responses excluded as model inputs. The page states that the estimate is not an individual diagnosis and does not prove a false memory. No GRU prediction was present for the visual or spatial sessions in acceptance checks.
- **Integration fix:** The results view previously relied on a GRU prediction to obtain the critical-lure name, although the model can fail and the lure is intentionally omitted from the presented-stimuli response. The completed word-session results API now includes the stored lure word; the page uses that value. The field is additive and leaves the request/API storage contract unchanged. The GRU explanatory copy was also corrected to describe the model’s actual timing and inputs.
- **Unavailable backend:** Attempting to start the experiment with the backend stopped showed an `Experiment Error` with “Failed to fetch”; no session was created.

### Visual Memory — `/experiments/visual-memory`

- **Browser flow and images:** Instructions loaded; backend supplied 15 target images and 10 session-specific foils. Actual local SVG illustrations appeared in study and recognition phases with meaningful image names. Recognition presented the mixed set, with no target/foil distinction in the selection controls. The visible order differed from the stored stimulus order, consistent with the client-side shuffle.
- **Scoring:** Selecting one known study target (Tree) and one known backend foil (Mirror) produced 1 hit, 14 misses, 1 false alarm, and 9 correct rejections. The result breakdown identified each item consistently with the session’s target and foil records. Accuracy was 40.0% (10/25 correct decisions), d′ was −0.22, and criterion c was +1.21.
- **Signal detection:** The displayed d′ and c values are consistent with the code’s finite-sample correction and the observed hit/false-alarm rates. A separate zero-selection submission succeeded and returned 0 hits, 15 misses, 0 false alarms, 10 correct rejections, 40.0% accuracy, d′ −0.17, and c +1.78. The finite-sample correction keeps d′ and c finite at the response-rate boundaries.
- **Model separation:** Acceptance checks verified no GRU predictions for visual sessions. The result text identifies behavioural signal-detection scoring and disclaims interpreting a selection as proof of subjective memory.
- **Unavailable backend:** Starting with the backend stopped displayed an `Experiment Error` with “Failed to fetch”.

### Spatial Memory — `/experiments/memory-delay`

- **Browser flow and timing:** Instructions accurately described remembering objects and positions, the 4×4 reconstruction, and the arithmetic delay. The backend supplied eight spatial objects with generated cell positions. Browser timing showed the 20-second study phase followed by the 15-second arithmetic distraction and reconstruction phase.
- **Assets and interaction:** All eight study SVGs reported complete image loading with nonzero natural width. The reconstruction grid exposed row/column labels to assist navigation, and object controls were keyboard-operable. A keyboard Space action selected an object; the grid accepted Enter placement. Mouse placement also worked. The interface prevented duplicate object placement by moving an already placed object instead of duplicating it. Five objects were intentionally left unplaced.
- **Scoring:** Against the backend-generated layout, the submission produced two exact matches, one misplaced object, and five missing objects. The displayed spatial accuracy was 25.0% (2/8). The misplaced object’s Euclidean displacement was √5; averaged over the three placed objects this yielded 0.75 grid cells. Per-object result details agreed with both original and reconstructed boards.
- **Method separation:** The service-level acceptance test verified spatial metrics, zero DRM word-recall counts, and no ML prediction. The spatial browser result contained only spatial metrics and no word-list recall score.
- **Unavailable backend:** Starting with the backend stopped displayed an `Experiment Error` with “Failed to fetch”.

## Cross-experiment and API checks

- Each route’s browser session had a unique backend `session_id`; stimuli, responses, and results were retrieved by that ID. Two separate Visual Memory runs returned different target/foil sets and independent scores. Word, visual, and spatial sessions remained separated by experiment type and scoring path.
- Browser network/server logs showed successful `POST /api/experiments/start`, session-scoped stimuli retrieval, the correct submission route (`/submit` or `/submit-visual-recognition`), and `GET /results` responses for completed sessions.
- Navigation links exposed the three correct experiment routes in the shared experiment navigation, and the visual/spatial results pages linked to the next/preceding experiment as expected.
- Backend unavailable handling was exercised on all three start flows; each displayed an error and returned to the instructions state.
- The recognition grid’s image choices and the reconstruction controls had accessible names. Spatial keyboard placement was exercised. Responsive layout behavior and full keyboard-only traversal of every element were not exhaustively tested.

## Technical verification

| Check | Result |
|---|---|
| `npm run build` (frontend) | **PASS** — Next.js production build compiled and generated all 12 static pages, including all three experiment routes. |
| `npx tsc --noEmit` (frontend) | **PASS** — no TypeScript diagnostics. |
| `python -m compileall -q app` (backend) | **PASS** — no syntax errors. |
| `python tests/test_backend.py` | **PASS** — 60/60 script assertions. This is a direct Python test script, not a pytest test module. |
| `python tests/verify_acceptance.py` | **PASS** — 59/59 acceptance checks, including DRM, visual decoupling, and spatial scoring. |
| `python -m pytest ml/tests -q` | **PASS** — 36 passed; one dependency deprecation warning. |
| `python -m pytest tests/test_backend.py -q` | **NOT APPLICABLE** — this script does not define pytest tests; use the direct Python invocation above. |
| `python tests/test_fast.py` | **INCOMPLETE** — unit checks passed until HTTP route tests, then TestClient stalled during setup. |
| `python tests/smoke_test.py` | **INCOMPLETE** — stalled at TestClient setup after deprecated `httpx` warning. |
| Browser E2E against FastAPI + disposable SQLite | **PASS** — all three experiments completed through results; additionally verified Visual Memory zero-selection and backend-unavailable error states. |

ML artifacts and research data were read by the existing model/tests and were not modified or retrained. No dependencies, database schema, backend APIs, or methodology were changed.

## Changes made during this integration review

1. **False Memory results resilience:** Added a completed-session critical-lure field sourced from the stored lure record so results do not depend on GRU prediction availability. Updated the page to use it and corrected explanatory copy about when/how the GRU estimate is computed.
2. **Spatial acceptance test alignment:** Updated the stale spatial acceptance case to submit an exact placement, a misplaced placement, and missing objects, then assert spatial metrics and absence of DRM/GRU scoring. The previous assertions expected the superseded word-recall behavior.
3. **This report:** Added the final integration review document.

## Files changed during this review

- `backend/app/services/experiment_service.py`
- `backend/app/api/routes/experiments.py`
- `backend/tests/verify_acceptance.py`
- `frontend/src/types/api.ts`
- `frontend/src/pages/experiments/word-association.tsx`
- `docs/final_integration_review.md`

## Remaining limitations

- Repair the deprecated/stalling `TestClient` setup in `backend/tests/test_fast.py` and `backend/tests/smoke_test.py`, then rerun their HTTP route assertions in CI.
- Perform a responsive viewport test and a fuller keyboard-only accessibility pass before making a formal accessibility conformance claim.
- The review database is disposable test data. It is outside the repository and was created only for browser E2E; no production or research records were used.
