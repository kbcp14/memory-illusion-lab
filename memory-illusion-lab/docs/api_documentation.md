# Memory Illusion Lab — API Documentation

This document describes the REST API exposed by the FastAPI backend for the **Memory Illusion Lab** platform.

The interactive Swagger UI is available at `/docs`, and ReDoc is available at `/redoc` when the application is running.

---

## 1. System & Health Endpoints

### `GET /api/health`
Health check for the backend application and database connectivity.

**Response (200 OK):**
```json
{
  "status": "ok",
  "app": "Memory Illusion Lab API",
  "version": "3.0.0",
  "database": "connected"
}
```

### `GET /api/health/models`
Inspects which machine learning models and vocabulary artifacts are loaded in memory.

**Response (200 OK):**
```json
{
  "gru": true,
  "rf_pre_recall": true,
  "rf_post_recall": true,
  "word2idx": true,
  "drm_wordlists": true
}
```

---

## 2. Machine Learning Prediction Endpoints

### `POST /api/predict/false-recall`
**Primary Deep Learning Model (GRU Sequence Model)**.
Predicts the likelihood of critical-lure false recall using *only* pre-recall information (stimulus word sequence and retention condition).

> **Important Note:** This endpoint strictly rejects recall-derived features. Predictions are experimental estimates based on patterns from 488 study participants, not psychological or medical diagnoses.

**Request Body:**
```json
{
  "lure_word": "sleep",
  "studied_words": "bed rest pillow dream awake tired night comfort",
  "sleep_condition": "immediate",
  "is_delayed": 0
}
```

**Response (200 OK):**
```json
{
  "model_name": "gru",
  "prediction_type": "pre_recall",
  "lure_word": "sleep",
  "studied_words": "bed rest pillow dream awake tired night comfort",
  "sleep_condition": "immediate",
  "predicted_probability": 0.50072,
  "classification": 0,
  "threshold_used": 0.5031,
  "model_version": "2.0",
  "disclaimer": "This is an experimental ML estimate based on trained patterns from 488 research participants. It is NOT a psychological assessment or diagnosis."
}
```

---

### `POST /api/predict/post-recall-analysis`
**Retrospective Analysis (Random Forest Model)**.
Evaluates observed performance metrics (such as participant's actual studied recall rate and serial recall position) to understand false recall patterns after the recall test has taken place.

> **Caution:** This is clearly designated as **post-recall analysis**, not prospective prediction. Recall-derived features are mandatory for this endpoint.

**Request Body:**
```json
{
  "lure_word": "sleep",
  "sleep_condition": "immediate",
  "is_delayed": 0,
  "studied_recall_rate": 0.75,
  "n_studied_recalled": 6.0,
  "mean_serial_position": 3.5
}
```

**Response (200 OK):**
```json
{
  "model_name": "random_forest",
  "prediction_type": "post_recall",
  "lure_word": "sleep",
  "sleep_condition": "immediate",
  "studied_recall_rate": 0.75,
  "predicted_probability": 0.629531,
  "classification": 1,
  "threshold_used": 0.5714,
  "model_version": "2.0",
  "disclaimer": "POST-RECALL RETROSPECTIVE ANALYSIS only. Uses recall-derived features unavailable before the memory test. This is not a prospective prediction."
}
```

---

### `GET /api/predict/drm-lists`
Lists all 20 verified Deese–Roediger–McDermott word lists and their critical lure words.

**Response (200 OK):**
```json
{
  "total_lists": 20,
  "lists": [
    {
      "lure_word": "sleep",
      "studied_words": ["bed", "rest", "awake", "tired", "dream", "snore", "yawn", "blanket"],
      "list_length": 8
    }
  ]
}
```

---

## 3. Experiment Session Management Endpoints

### `POST /api/experiments/start`
Initializes a new participant session for one of three cognitive psychology experiment paradigms.

**Request Body:**
```json
{
  "experiment_type": "word_association",
  "study_condition": "immediate",
  "retention_interval": "immediate"
}
```
*Valid `experiment_type` values:* `word_association` (DRM paradigm), `visual_memory` (recognition memory with foils), `memory_delay` (retention interval comparison).

**Response (201 Created):**
```json
{
  "session_id": "902f5167-53e2-4e7f-abbb-7965dec3deb2",
  "experiment_type": "word_association",
  "study_condition": "immediate",
  "retention_interval": "immediate",
  "status": "started",
  "started_at": "2026-11-19T11:57:30Z"
}
```

---

### `GET /api/experiments/{session_id}`
Retrieves session metadata and current status (`started` or `completed`).

---

### `GET /api/experiments/{session_id}/stimuli`
Retrieves stimuli to present to the user during the study phase.
*Guaranteed property:* Critical lures are never presented during study (`was_presented=False` is excluded from this response).

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "stimulus_text": "chilly",
    "stimulus_type": "studied_word",
    "presentation_order": 1,
    "is_critical_lure": false,
    "was_presented": true
  }
]
```

---

### `POST /api/experiments/{session_id}/submit`
Submits participant responses, calculates behavioral scores, and generates automated model predictions for DRM tasks. Prevents duplicate submissions.

**Request Body:**
```json
{
  "responses": [
    { "participant_response": "sleep", "response_time_ms": 1420.5 },
    { "participant_response": "chilly", "response_time_ms": 2100.0 }
  ]
}
```

---

### `GET /api/experiments/{session_id}/results`
Fetches complete experimental scoring and model predictions for a completed session.

**Response (200 OK):**
```json
{
  "session_id": "902f5167-53e2-4e7f-abbb-7965dec3deb2",
  "experiment_type": "word_association",
  "status": "completed",
  "scoring": {
    "correct_recall_count": 1,
    "false_recall_count": 1,
    "intrusion_count": 0,
    "omission_count": 7,
    "studied_recall_rate": 0.125,
    "false_recall_rate": 1.0,
    "correct_recognition_rate": 0.0,
    "false_recognition_rate": 0.0
  },
  "ml_predictions": [
    {
      "model_name": "gru",
      "prediction_type": "pre_recall",
      "lure_word": "cold",
      "predicted_probability": 0.50072,
      "classification": 0,
      "threshold_used": 0.5031,
      "model_version": "2.0",
      "disclaimer": "Experimental ML estimate. Not a psychological assessment."
    }
  ]
}
```

---

## 4. Analytics & Dataset Statistics Endpoints

All dataset and model statistics are dynamically read from verified research artifacts (`ml/artifacts/`).

- `GET /api/dataset/summary` — Full 488-participant OSF DRM dataset statistics.
- `GET /api/analytics/false-recall-by-condition` — Empirical false recall rates across immediate, wake, and sleep conditions.
- `GET /api/analytics/top-critical-lures?top_n=15` — Highest vulnerability DRM critical lures.
- `GET /api/analytics/retention-comparison` — Retention interval comparison (immediate vs 12-hour delayed).
- `GET /api/analytics/memory-distortion` — Empirical findings on serial position effects and spreading activation.
- `GET /api/model/metrics` — Validated test-set performance metrics across all models.
- `GET /api/model/comparison` — Pre-recall vs post-recall comparative analysis.
- `GET /api/model/feature-importance` — Random Forest Gini feature importances.
