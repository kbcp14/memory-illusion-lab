# Project Overview

**Memory Illusion Lab** is an open‑source web platform that lets participants experience three classic cognitive‑psychology memory paradigms:

1. **Verbal False Memory (DRM)** – a word‑association list where a critical lure (e.g., *sleep*) is never shown but is often falsely recalled.
2. **Visual Recognition Memory** – participants study a set of real‑world images and later identify which pictures were seen.
3. **Spatial Memory & Retention** – a 4 × 4 grid task in which objects are placed, a short distractor is introduced, and participants reconstruct the layout.

The platform combines:
- **Phase 1**: curated DRM word lists and an image‑stimulus library.
- **Phase 2**: pre‑recall GRU, Random‑Forest and Feed‑Forward models trained on the DRM dataset (no retraining in this phase).
- **Phase 3**: a FastAPI backend that stores sessions, scores responses, and serves model predictions.
- **Phase 4**: a Next.js (React) frontend with a clean academic UI, a research hub, and the three distinct experiments.

All components are deliberately modular so that researchers can replace the dataset, add new experiments, or plug in alternative models without touching unrelated code.

---

**Key Features**
- Anonymous session tracking (SQLite database, GDPR‑friendly).
- Strict separation of model inference from visual/spatial tasks.
- Real‑time scoring with behavioural metrics (hit‑rate, false‑alarm rate, d′, spatial accuracy).
- Fully responsive design adhering to the lab’s branding.
- Comprehensive automated acceptance test suite (55 tests, 100 % pass).

---

**Intended Use**
- Undergraduate labs teaching memory distortion.
- Demonstrations for cognitive‑psychology seminars.
- Small‑scale data collection for research proposals (with ethical approval).

---

*The repository lives under `scratch/memory-illusion-lab/` and is ready for a production build (`npm run build`) and deployment on any static‑site host.*