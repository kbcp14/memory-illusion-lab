# Memory Illusion Lab — Database Schema Documentation

The database is built on **SQLAlchemy 2.0** ORM models, supporting both **PostgreSQL** in production and **SQLite** during local development and testing.

---

## Entity Relationship Overview

```
 [experiment_sessions] (PK: session_id)
      │
      ├──< 1:N >── [experiment_stimuli]
      │
      ├──< 1:N >── [experiment_responses]
      │
      ├──< 1:1 >── [experiment_results]
      │
      └──< 1:N >── [model_predictions]
```

---

## 1. `experiment_sessions`

Stores anonymous session tokens and high-level experimental parameters.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | Integer | PK, Autoincrement | Internal row ID |
| `session_id` | String(36) | Unique, Index, Not Null | Anonymous UUID string |
| `experiment_type` | String(32) | Not Null | `word_association` \| `visual_memory` \| `memory_delay` |
| `study_condition` | String(32) | Nullable | `immediate` \| `wake` \| `sleep` |
| `retention_interval` | String(16) | Nullable | `immediate` \| `12h` |
| `started_at` | DateTime(tz) | Server Default (UTC) | Session start timestamp |
| `completed_at` | DateTime(tz) | Nullable | Session completion timestamp |
| `status` | String(16) | Default `started` | `started` \| `completed` \| `abandoned` |

---

## 2. `experiment_stimuli`

Stores the stimuli prepared for a session.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | Integer | PK, Autoincrement | Internal row ID |
| `session_id` | String(36) | FK (`experiment_sessions.session_id`), CASCADE | Parent session |
| `stimulus_text` | String(256) | Not Null | Word or object identifier |
| `stimulus_type` | String(32) | Not Null | `studied_word` \| `critical_lure` \| `distractor` \| `image` |
| `presentation_order` | Integer | Not Null | Sequential study position (1..N) |
| `is_critical_lure` | Boolean | Default `False` | True if this is the unpresented critical lure |
| `was_presented` | Boolean | Default `True` | False for critical lures and recognition distractors |

---

## 3. `experiment_responses`

Stores participant recall or recognition inputs.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | Integer | PK, Autoincrement | Internal row ID |
| `session_id` | String(36) | FK (`experiment_sessions.session_id`), CASCADE | Parent session |
| `stimulus_id` | Integer | FK (`experiment_stimuli.id`), SET NULL | Optional matching stimulus ID |
| `participant_response` | String(512) | Not Null | Case-normalized participant response |
| `response_type` | String(32) | Nullable | `correct_recall` \| `false_recall` \| `intrusion` \| `correct_recognition` \| `false_recognition` |
| `response_time_ms` | Float | Nullable | Latency in milliseconds |
| `submitted_at` | DateTime(tz) | Server Default (UTC) | Submission timestamp |

---

## 4. `experiment_results`

Stores aggregated behavioural performance metrics per session.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | Integer | PK, Autoincrement | Internal row ID |
| `session_id` | String(36) | FK (`experiment_sessions.session_id`), Unique, CASCADE | 1:1 with session |
| `correct_recall_count` | Integer | Default 0 | Correctly recalled studied items |
| `false_recall_count` | Integer | Default 0 | Erroneously recalled critical lures |
| `intrusion_count` | Integer | Default 0 | Non-studied, non-lure intrusions |
| `omission_count` | Integer | Default 0 | Studied items omitted |
| `studied_recall_rate` | Float | Default 0.0 | Fraction of studied items recalled (0.0 – 1.0) |
| `false_recall_rate` | Float | Default 0.0 | Binary or rate metric for false lure recall |
| `correct_recognition_count`| Integer | Default 0 | Hits in visual recognition |
| `false_recognition_count` | Integer | Default 0 | False alarms in visual recognition |
| `correct_recognition_rate` | Float | Default 0.0 | Hit rate (0.0 – 1.0) |
| `false_recognition_rate` | Float | Default 0.0 | False alarm rate (0.0 – 1.0) |
| `completed_at` | DateTime(tz) | Server Default (UTC) | Calculation completion timestamp |

---

## 5. `model_predictions`

Stores deep learning and machine learning model predictions linked to experiment sessions or standalone API calls.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | Integer | PK, Autoincrement | Internal row ID |
| `session_id` | String(36) | Index, Not Null | Session ID or `"standalone"` |
| `model_name` | String(64) | Not Null | `gru` \| `random_forest` \| `feedforward_nn` |
| `prediction_type` | String(32) | Not Null | `pre_recall` \| `post_recall` |
| `lure_word` | String(128) | Not Null | Critical lure evaluated |
| `studied_words` | String(512) | Not Null | Space-separated sequence studied |
| `sleep_condition` | String(16) | Not Null | Experimental condition code |
| `predicted_probability` | Float | Not Null | Model output probability (0.0 – 1.0) |
| `classification` | Integer | Not Null | Binary decision (0 or 1) based on validation threshold |
| `threshold_used` | Float | Not Null | Validation-tuned decision threshold |
| `model_version` | String(32) | Default `"2.0"` | Artifact model version |
| `is_experimental` | Boolean | Default `True` | Academic research disclaimer flag |
| `created_at` | DateTime(tz) | Server Default (UTC) | Inference timestamp |
