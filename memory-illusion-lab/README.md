# Memory Illusion Lab
## A Deep Learning-Based Web Platform for Analysing and Predicting Human Memory Distortion

**Memory Illusion Lab** is an academic cognitive psychology research platform and full-stack web application. It combines cognitive psychology concepts, deep learning implementation, empirical research data from the Open Science Framework (OSF), and a modern interactive web platform.

---

## 1. Project Overview

- **Problem Statement**: Human memory is reconstructive, not reproductive. People routinely omit studied items, experience interference, or falsely remember unpresented words that are semantically associated (the Deese–Roediger–McDermott paradigm).
- **Core Research Question**: Can a deep learning model learn patterns from human memory experiments and predict the likelihood of false recall based on stimulus sequences and experimental conditions?
- **Dataset**: 534 participants collected / 488 participants in confirmatory analysis from OSF (DOI: `10.5334/jopd.98`, URL: `https://osf.io/p5jrh/`). 9,760 observations across 20 DRM lists and 3 conditions (immediate, wake, sleep).
- **Primary Model**: PyTorch Gated Recurrent Unit (GRU) sequence model trained on sequential word presentations (Test ROC-AUC: **0.6104**, PR-AUC: **0.1798**).

---

## 2. System Architecture

```
memory-illusion-lab/
├── ml/                           # Phase 1 & Phase 2: Machine Learning Pipeline
│   ├── data/raw/                 # Original OSF research data
│   ├── data/processed/           # Cleaned features (train, val, test splits)
│   ├── training/                 # Model trainers (RF, FFNN, GRU)
│   ├── evaluation/               # Evaluators, charts, comparison metrics
│   ├── inference/                # Core ML inference wrapper
│   └── artifacts/                # 60+ trained weights, metrics & EDA plots
├── backend/                      # Phase 3: FastAPI Backend
│   ├── app/                      # Main, routes, models, schemas, services
│   ├── tests/                    # 60-test automated test suite (60/60 passing)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                     # Phase 4: Next.js + React + Tailwind + Recharts
│   ├── src/pages/                # 8 complete application pages
│   ├── src/components/           # Reusable UI, Layout, Cards, Disclaimers
│   ├── src/services/             # Typed API integration client
│   ├── Dockerfile
│   └── package.json
├── docs/                         # Comprehensive documentation
│   ├── api_documentation.md
│   ├── database_schema.md
│   └── dataset_documentation.md
└── docker-compose.yml            # Multi-container orchestration (PostgreSQL, FastAPI, Next.js)
```

---

## 3. Implemented Cognitive Experiments

The platform hosts three distinct, experimentally diversified cognitive psychology paradigms:

1. **Verbal False Memory Test (`/experiments/word-association`)**:
   - *Paradigm:* Deese–Roediger–McDermott (DRM) free-recall experiment.
   - *Workflow:* 1.8-second rapid serial visual presentation of 8 semantically linked words &rarr; free-recall text entry &rarr; automatic categorization into correct recall, false recall of the unpresented critical lure, and intrusions.
   - *Deep Learning:* Live inference via the PyTorch GRU pre-recall sequence model (calibrated threshold 0.5031).

2. **Visual Recognition Memory Test (`/experiments/visual-memory`)**:
   - *Paradigm:* Perceptual recognition memory using 44 local, royalty-free SVG object illustrations (`public/images/visual-memory/`).
   - *Workflow:* 20-second visual examination of 15 target images &rarr; recognition test among 25 randomized items (15 targets + 10 unseen distractor foils).
   - *Metrics:* Empirical Signal Detection Theory ($d'$, criterion $c$) with Hautus (1995) log-linear extreme-rate correction. Strictly decoupled from the DRM word GRU.

3. **Spatial Memory & Retention (`/experiments/memory-delay`)**:
   - *Paradigm:* 4 &times; 4 coordinate grid binding and working-memory rehearsal suppression.
   - *Workflow:* 20-second study of 8 objects placed on a 4 &times; 4 grid &rarr; 15-second active arithmetic distractor challenge (Brown-Peterson paradigm) &rarr; interactive click-to-place board reconstruction.
   - *Metrics:* Exact cell coordinate matches, Euclidean displacement error ($\Delta$ grid units), and side-by-side board comparison. Measures working memory retention; strictly decoupled from the DRM GRU and does not simulate 12h biological sleep consolidation.

---

## 4. Quick Start

### Option A: Local Development (SQLite + Local Servers)

1. **Start Backend**:
   ```powershell
   cd backend
   pip install -r requirements.txt
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   - Swagger API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

2. **Start Frontend**:
   ```powershell
   cd frontend
   npm run dev
   ```
   - Web Platform: [http://localhost:3000](http://localhost:3000)

### Option B: Production (Docker Compose + PostgreSQL)

```bash
docker-compose up --build
```
- Frontend: [http://localhost:3000](http://localhost:3000)
- Backend API: [http://localhost:8000](http://localhost:8000)
- PostgreSQL Database: `localhost:5432`

---

## 5. Verification & Testing

- **Machine Learning Tests**: `python ml/tests/test_preprocessing.py` (36/36 passed)
- **Backend Test Suite**: `python backend/tests/test_backend.py` (60/60 passed)
- **Frontend Production Build**: `npm run build` in `frontend` (10/10 routes compiled & statically optimized)
