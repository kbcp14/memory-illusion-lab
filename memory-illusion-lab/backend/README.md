# Memory Illusion Lab — Backend README

## Overview

This is the **FastAPI backend** for the Memory Illusion Lab — a cognitive psychology research platform that studies DRM false memory formation using deep learning.

## Stack

| Component      | Technology                                      |
|----------------|-------------------------------------------------|
| API framework  | FastAPI 0.115+                                  |
| Database       | SQLite (dev) / PostgreSQL (production)          |
| ORM            | SQLAlchemy 2.0                                  |
| Validation     | Pydantic v2                                     |
| ML models      | PyTorch (GRU) + scikit-learn (Random Forest)    |
| Docs           | Swagger UI at `/docs` / ReDoc at `/redoc`       |

## Project Structure

```
backend/
├── app/
│   ├── main.py                      # FastAPI app entry point
│   ├── core/
│   │   └── config.py                # Environment-based settings
│   ├── database/
│   │   ├── base.py                  # SQLAlchemy declarative base
│   │   └── connection.py            # Engine, session, table creation
│   ├── models/                      # SQLAlchemy ORM models
│   │   ├── experiment.py            # experiment_sessions
│   │   ├── stimulus.py              # experiment_stimuli
│   │   ├── response.py              # experiment_responses
│   │   ├── result.py                # experiment_results
│   │   └── prediction.py           # model_predictions
│   ├── schemas/                     # Pydantic request/response schemas
│   │   ├── experiment.py
│   │   ├── prediction.py
│   │   └── analytics.py
│   ├── services/
│   │   ├── model_service.py         # ML model loading + inference
│   │   ├── experiment_service.py    # Session CRUD + scoring dispatch
│   │   ├── scoring_service.py       # Experiment scoring logic
│   │   └── analytics_service.py    # Analytics from ml/artifacts/
│   └── api/routes/
│       ├── health.py                # GET /api/health
│       ├── predictions.py           # POST /api/predict/*
│       ├── experiments.py           # POST/GET /api/experiments/*
│       ├── analytics.py             # GET /api/analytics/*
│       └── models.py                # GET /api/model/*
├── tests/
│   └── test_backend.py              # 40+ automated tests
├── requirements.txt
├── Dockerfile
└── .env.example
```

## Quick Start (Local Dev — SQLite)

```powershell
# From project root
cd C:\Users\spand\.gemini\antigravity\scratch\memory-illusion-lab

# Install dependencies
pip install -r backend/requirements.txt

# Run the server
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Then visit:
- **Swagger UI**: http://localhost:8000/docs
- **Health check**: http://localhost:8000/api/health
- **Dataset summary**: http://localhost:8000/api/dataset/summary

## Quick Start (Docker + PostgreSQL)

```bash
docker-compose up --build
```

## Run Tests

```powershell
cd C:\Users\spand\.gemini\antigravity\scratch\memory-illusion-lab\backend
$env:PYTHONIOENCODING="utf-8"
python tests/test_backend.py
```

## API Endpoints

### Health
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | App + DB status |
| GET | `/api/health/models` | Loaded model status |

### Predictions
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/predict/false-recall` | GRU pre-recall prediction |
| POST | `/api/predict/post-recall-analysis` | RF post-recall analysis |
| GET | `/api/predict/drm-lists` | All 20 DRM word lists |

### Experiments
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/experiments/start` | Create experiment session |
| GET | `/api/experiments/{session_id}` | Session metadata |
| GET | `/api/experiments/{session_id}/stimuli` | Presented stimuli |
| POST | `/api/experiments/{session_id}/submit` | Submit responses |
| GET | `/api/experiments/{session_id}/results` | Results + predictions |

### Analytics (Real research data)
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/dataset/summary` | OSF dataset statistics |
| GET | `/api/analytics/false-recall-by-condition` | Rates by condition |
| GET | `/api/analytics/top-critical-lures` | Top lure words |
| GET | `/api/analytics/retention-comparison` | Immediate vs delayed |
| GET | `/api/analytics/memory-distortion` | Distortion summary |

### Model Info
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/model/metrics` | Test-set metrics for all models |
| GET | `/api/model/comparison` | Cross-model comparison |
| GET | `/api/model/feature-importance` | RF feature importances |

## Model Architecture

### GRU (Primary — Pre-Recall)
- Input: studied word sequence (up to 8 words) + condition vector
- Embedding → GRU (2 layers, 64 hidden) → Dropout → Dense → Sigmoid
- Test ROC-AUC: **0.6104**
- Checkpoint: `ml/artifacts/gru_pre_recall.pt`

### Random Forest (Post-Recall Analysis)
- Uses recall-derived features (studied_recall_rate, serial position)
- Test ROC-AUC: **0.8454** — retrospective analysis only
- Not a prospective predictor

## Important Notes

> ⚠ **Pre-recall predictions use ONLY pre-test features.** No recall-derived
> features (studied_recall_rate, etc.) are passed to the GRU or pre-recall RF.

> ⚠ **Post-recall analysis is clearly labelled.** The endpoint disclaimer
> explicitly states this is retrospective analysis, not prospective prediction.

> ⚠ **Models are loaded once at startup.** No retraining occurs at runtime.

> ⚠ **All analytics values come from real ml/artifacts/ JSON files.** Nothing
> is hardcoded.
