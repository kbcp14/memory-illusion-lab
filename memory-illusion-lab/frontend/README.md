# Memory Illusion Lab — Frontend Documentation

This is the **Next.js / React / TypeScript / Tailwind CSS** frontend web application for the **Memory Illusion Lab** platform.

---

## 1. Features & Pages

| Route | Page | Purpose |
|---|---|---|
| `/` | Landing Page | Scientific introduction, research overview, dataset facts, how-it-works guide |
| `/dashboard` | Research Dashboard | Interactive metrics, condition comparison, top critical lures chart, distortion analysis |
| `/experiments/word-association` | Word Association Test | Classic DRM paradigm with timed 1.8s word presentation, free recall, and live GRU inference |
| `/experiments/visual-memory` | Visual Memory Test | Object recognition protocol measuring hits, false recognition, and misses |
| `/experiments/memory-delay` | Memory Delay Test | Evaluates retention decay across immediate and 15s distractor delay conditions |
| `/analysis` | Memory Analysis | In-depth exploration of spreading activation, serial position curves, and semantic illusions |
| `/models` | Model Performance | Complete test set evaluation across GRU, Random Forest, and Feedforward models |
| `/about` | About the Research | Methodology, OSF dataset documentation, DRM history, and research disclaimer |

---

## 2. Key Architecture Principles

1. **Strict Model Isolation**:
   - The primary **GRU sequence model** is only triggered for the DRM Word Association test.
   - The visual memory and delay tests use dedicated behavioral scoring.
   - Post-recall Random Forest analysis is strictly categorized as retrospective.

2. **Real Data First**:
   - All dataset metrics, condition comparisons, and model evaluations are retrieved dynamically from the FastAPI backend endpoints (`/api/dataset/summary`, `/api/model/metrics`, etc.).
   - No research numbers or performance metrics are hardcoded.

3. **Responsible Science**:
   - Every experiment and model output explicitly distinguishes **Observed Behaviour** (what the user recalled) from **Model Prediction** (statistical probability).
   - Prominent scientific disclaimers clarify that predictions are educational research estimates, not psychological evaluations.

---

## 3. Technology Stack

- **Framework**: Next.js 14
- **Language**: TypeScript 5
- **Styling**: Tailwind CSS
- **Data Visualization**: Recharts
- **Icons**: Lucide React
- **HTTP Client**: Typed native fetch service (`src/services/api.ts`)

---

## 4. Getting Started (Local Development)

### Prerequisites
1. Ensure the FastAPI backend is running on `http://localhost:8000`:
   ```powershell
   cd backend
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. Start the frontend:
   ```powershell
   cd frontend
   npm run dev
   ```
   Open [http://localhost:3000](http://localhost:3000) in your browser.

### Production Build
```powershell
cd frontend
npm run build
npm start
```
