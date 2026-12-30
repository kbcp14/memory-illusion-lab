"""Quick integration smoke test — no torch, no test framework."""
import sys, time, os
sys.path.insert(0, '.')
sys.path.insert(0, r'C:\Users\spand\.gemini\antigravity\scratch\memory-illusion-lab\ml\training')
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.base import Base
import app.models  # register all ORM models

engine = create_engine('sqlite:///:memory:', connect_args={'check_same_thread': False})
Base.metadata.create_all(bind=engine)
Sess = sessionmaker(bind=engine)

from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.database.connection import get_db
from app.api.routes import health, analytics, experiments
from app.api.routes import models as mr
from app.api.routes import predictions

app2 = FastAPI()
app2.include_router(health.router)
app2.include_router(analytics.router)
app2.include_router(experiments.router)
app2.include_router(mr.router)
app2.include_router(predictions.router)

def _db():
    db = Sess()
    try:
        yield db
    finally:
        db.close()

app2.dependency_overrides[get_db] = _db
client = TestClient(app2, raise_server_exceptions=False)

results = []

def check(label, condition, detail=""):
    if condition:
        print(f"  PASS  {label}")
        results.append(True)
    else:
        print(f"  FAIL  {label}  {detail}")
        results.append(False)

# Health
r = client.get("/api/health")
check("health endpoint", r.status_code == 200)
check("health has status key", "status" in r.json())

# Analytics
r = client.get("/api/dataset/summary")
check("dataset summary 200", r.status_code == 200)
d = r.json()
check("n_participants=488", d.get("n_participants") == 488)
check("n_total_rows=9760",  d.get("n_total_rows")   == 9760)
check("n_drm_lists=20",     d.get("n_drm_lists")    == 20)
check("false_recall_rate range", 0 < d.get("false_recall_rate", 0) < 1)

r = client.get("/api/analytics/false-recall-by-condition")
check("by_condition 200", r.status_code == 200)
check("by_condition has items", len(r.json()) >= 2)

r = client.get("/api/analytics/top-critical-lures")
check("top_lures 200", r.status_code == 200)
for item in r.json():
    check("lure_word key", "lure_word" in item)
    break

r = client.get("/api/analytics/top-critical-lures?top_n=5")
check("top_n param works", len(r.json()) <= 5)

r = client.get("/api/analytics/retention-comparison")
check("retention 200", r.status_code == 200)
check("immediate_rate key", "immediate_rate" in r.json())

r = client.get("/api/analytics/memory-distortion")
check("distortion 200", r.status_code == 200)
check("research_note key", "research_note" in r.json())

r = client.get("/api/model/metrics")
check("model_metrics 200", r.status_code == 200)

r = client.get("/api/model/comparison")
check("comparison 200", r.status_code == 200)
check("best_model key", "best_pre_recall_model" in r.json())

r = client.get("/api/model/feature-importance")
check("feature_importance 200", r.status_code == 200)

r = client.get("/api/predict/drm-lists")
check("drm_lists 200", r.status_code == 200)
check("total_lists >= 15", r.json().get("total_lists", 0) >= 15)

# Input validation
r = client.post("/api/predict/false-recall", json={
    "lure_word": "sleep", "studied_words": "bed rest",
    "sleep_condition": "nap", "is_delayed": 0
})
check("bad condition 422", r.status_code == 422)

r = client.post("/api/predict/post-recall-analysis", json={
    "lure_word": "sleep", "sleep_condition": "immediate", "is_delayed": 0,
    "studied_recall_rate": 2.5, "n_studied_recalled": 6.0, "mean_serial_position": 3.5
})
check("bad recall rate 422", r.status_code == 422)

r = client.post("/api/experiments/start", json={"experiment_type": "bogus_type"})
check("invalid exp type 422", r.status_code == 422)

# Experiment lifecycle
r = client.post("/api/experiments/start", json={"experiment_type": "word_association", "study_condition": "immediate"})
check("create WA 201", r.status_code == 201)
sid = r.json()["session_id"]
check("session_id present", bool(sid))
check("status=started", r.json()["status"] == "started")

r = client.get(f"/api/experiments/{sid}")
check("get session 200", r.status_code == 200)
check("session_id matches", r.json()["session_id"] == sid)

r = client.get(f"/api/experiments/nonexistent-session-id")
check("get nonexistent 404", r.status_code == 404)

r = client.get(f"/api/experiments/{sid}/stimuli")
check("stimuli 200", r.status_code == 200)
stimuli = r.json()
check("stimuli not empty", len(stimuli) > 0)
check("no lures in stimuli", all(s["is_critical_lure"] is False for s in stimuli))
check("all presented", all(s["was_presented"] is True for s in stimuli))

# Submit and score
r = client.post(f"/api/experiments/{sid}/submit", json={
    "responses": [{"participant_response": "sleep"}, {"participant_response": "bed"}]
})
check("submit 200", r.status_code == 200)
check("status=completed", r.json()["status"] == "completed")

r = client.post(f"/api/experiments/{sid}/submit", json={
    "responses": [{"participant_response": "sleep"}]
})
check("duplicate submit 400", r.status_code == 400)

r = client.get(f"/api/experiments/{sid}/results")
check("results 200", r.status_code == 200)
check("scoring not None", r.json()["scoring"] is not None)
check("false_recall_count=1", r.json()["scoring"]["false_recall_count"] == 1)

# Before submit
r2 = client.post("/api/experiments/start", json={"experiment_type": "word_association"})
sid2 = r2.json()["session_id"]
r3 = client.get(f"/api/experiments/{sid2}/results")
check("results before submit 400", r3.status_code == 400)

# Visual memory
r = client.post("/api/experiments/start", json={"experiment_type": "visual_memory"})
check("create VM 201", r.status_code == 201)
sid_vm = r.json()["session_id"]
stims = client.get(f"/api/experiments/{sid_vm}/stimuli").json()
words = [s["stimulus_text"] for s in stims[:3]]
r = client.post(f"/api/experiments/{sid_vm}/submit", json={
    "responses": [{"participant_response": w} for w in words]
})
check("VM submit 200", r.status_code == 200)
res = client.get(f"/api/experiments/{sid_vm}/results").json()
check("VM correct_recognition=3", res["scoring"]["correct_recognition_count"] == 3)

# Memory delay
r = client.post("/api/experiments/start", json={
    "experiment_type": "memory_delay", "study_condition": "sleep", "retention_interval": "12h"
})
check("create MD 201", r.status_code == 201)

# Empty responses
sid3 = client.post("/api/experiments/start", json={"experiment_type": "word_association"}).json()["session_id"]
r = client.post(f"/api/experiments/{sid3}/submit", json={"responses": []})
check("empty responses 422", r.status_code == 422)

# Model health (without models loaded)
r = client.get("/api/health/models")
check("model_health 200", r.status_code == 200)
for k in ["gru", "rf_pre_recall", "rf_post_recall"]:
    check(f"model_health has {k}", k in r.json())

# Pre-recall endpoint (503 expected if GRU not loaded, 200 if loaded)
r = client.post("/api/predict/false-recall", json={
    "lure_word": "sleep",
    "studied_words": "bed rest pillow dream awake tired night comfort",
    "sleep_condition": "immediate",
    "is_delayed": 0,
})
check("pre-recall accepts valid input", r.status_code in (200, 503))
if r.status_code == 200:
    check("probability in range", 0 <= r.json()["predicted_probability"] <= 1)
    check("prediction_type=pre_recall", r.json()["prediction_type"] == "pre_recall")
    check("disclaimer present", "disclaimer" in r.json())

passed = sum(results)
failed = len(results) - passed
print(f"\n{'='*55}")
print(f"  {len(results)} tests  |  {passed} passed  |  {failed} failed")
print(f"{'='*55}")
if failed:
    raise SystemExit(1)
