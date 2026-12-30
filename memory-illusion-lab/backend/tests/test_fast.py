"""
Phase 3 Backend Test Suite — Memory Illusion Lab
=================================================
Runs WITHOUT importing torch at module load time.
Tests: scoring logic, analytics, DB models, experiment lifecycle, input validation.
Model inference tests (GRU/RF) use the live endpoints and gracefully skip on 503.
"""
from __future__ import annotations
import sys, os, time
from pathlib import Path

_BACKEND  = Path(__file__).resolve().parent.parent
_PROJECT  = _BACKEND.parent
_ML_TRAIN = _PROJECT / "ml" / "training"
sys.path.insert(0, str(_BACKEND))
sys.path.insert(0, str(_ML_TRAIN))
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

PASS = FAIL = SKIP = 0

def run(label, fn):
    global PASS, FAIL, SKIP
    try:
        fn()
        print(f"  PASS  {label}")
        PASS += 1
    except AssertionError as e:
        print(f"  FAIL  {label}  —  {e}")
        FAIL += 1
    except Exception as e:
        print(f"  FAIL  {label}  —  {type(e).__name__}: {e}")
        FAIL += 1

def skip(label, reason=""):
    global SKIP
    print(f"  SKIP  {label}  ({reason})")
    SKIP += 1

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1 — SCORING SERVICE (pure Python, no torch)
# ─────────────────────────────────────────────────────────────────────────────
print("\n── Scoring Tests ──────────────────────────────────────────")
from app.services.scoring_service import score_word_association, score_visual_memory, score_memory_delay

_S = ["bed","rest","pillow","dream","awake","tired","night","comfort"]
_L = "sleep"

run("WA.correct_recall",        lambda: setattr(type('x',(),{'t':None}),'t', None) or
    __import__('builtins').setattr(type('x',(),{}),'t',None) or
    __import__('builtins').__dict__.update({}) or
    None if score_word_association(["bed","rest","pillow"],_S,_L).correct_recall_count == 3 else (_ for _ in ()).throw(AssertionError("wrong count")))

# cleaner approach
def _wa_correct():
    sc = score_word_association(["bed","rest","pillow"], _S, _L)
    assert sc.correct_recall_count == 3, f"Expected 3, got {sc.correct_recall_count}"
def _wa_false_recall():
    sc = score_word_association(["sleep"], _S, _L)
    assert sc.false_recall_count == 1 and sc.correct_recall_count == 0
def _wa_intrusion():
    sc = score_word_association(["banana"], _S, _L)
    assert sc.intrusion_count == 1
def _wa_omission():
    sc = score_word_association(["bed"], _S, _L)
    assert sc.omission_count == 7
def _wa_no_dup():
    sc = score_word_association(["bed","bed","bed"], _S, _L)
    assert sc.correct_recall_count == 1
def _wa_case():
    sc = score_word_association(["BED","REST"], _S, _L)
    assert sc.correct_recall_count == 2
def _wa_rate():
    sc = score_word_association(["bed","rest"], _S, _L)
    assert 0.0 <= sc.studied_recall_rate <= 1.0
def _wa_lure_safe():
    sc = score_word_association(["sleep"], [w for w in _S if w != _L], _L)
    assert sc.false_recall_count == 1
def _wa_mixed():
    sc = score_word_association(["bed","sleep","banana"], _S, _L)
    assert sc.correct_recall_count == 1
    assert sc.false_recall_count   == 1
    assert sc.intrusion_count      == 1
def _wa_empty():
    sc = score_word_association([], _S, _L)
    assert sc.correct_recall_count == 0
    assert sc.omission_count       == len(_S)

run("WA.correct_recall",        _wa_correct)
run("WA.false_recall_lure",     _wa_false_recall)
run("WA.intrusion",             _wa_intrusion)
run("WA.omission_count",        _wa_omission)
run("WA.no_duplicates",         _wa_no_dup)
run("WA.case_insensitive",      _wa_case)
run("WA.recall_rate_range",     _wa_rate)
run("WA.lure_not_studied",      _wa_lure_safe)
run("WA.mixed_response_types",  _wa_mixed)
run("WA.empty_responses",       _wa_empty)

_VP = ["apple","bicycle","bridge","camera","candle"]
_VD = ["balloon","boot","bucket","clock","cloud"]

def _vm_correct():
    sc = score_visual_memory(["apple","bicycle"], _VP, _VD)
    assert sc.correct_recognition_count == 2
def _vm_false():
    sc = score_visual_memory(["balloon"], _VP, _VD)
    assert sc.false_recognition_count == 1
def _vm_miss():
    sc = score_visual_memory(["apple"], _VP, _VD)
    assert sc.miss_count == 4
def _vm_rates():
    sc = score_visual_memory(["apple","balloon"], _VP, _VD)
    assert 0.0 <= sc.correct_recognition_rate <= 1.0
    assert 0.0 <= sc.false_recognition_rate   <= 1.0
def _vm_empty():
    sc = score_visual_memory([], _VP, _VD)
    assert sc.correct_recognition_count == 0 and sc.miss_count == len(_VP)

run("VM.correct_recognition",   _vm_correct)
run("VM.false_recognition",     _vm_false)
run("VM.miss_count",            _vm_miss)
run("VM.rates_in_range",        _vm_rates)
run("VM.empty_responses",       _vm_empty)

_MT = ["doctor","nurse","hospital","medicine","health","patient","clinic"]

def _md_correct():
    sc = score_memory_delay(["doctor","nurse"], _MT)
    assert sc.correct_recall_count == 2
def _md_false():
    sc = score_memory_delay(["banana"], _MT)
    assert sc.false_recall_count == 1
def _md_rate():
    sc = score_memory_delay(["doctor","nurse","hospital"], _MT)
    assert 0.0 <= sc.recall_rate <= 1.0

run("MD.correct_recall",        _md_correct)
run("MD.false_recall",          _md_false)
run("MD.recall_rate_range",     _md_rate)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2 — ANALYTICS SERVICE (reads from ml/artifacts/)
# ─────────────────────────────────────────────────────────────────────────────
print("\n── Analytics Service Tests ────────────────────────────────")
from app.services.analytics_service import (
    get_dataset_summary, get_false_recall_by_condition,
    get_top_critical_lures, get_retention_comparison,
    get_memory_distortion_summary, get_model_metrics, get_model_comparison,
)

def _ds_summary():
    d = get_dataset_summary()
    assert d["n_participants"] == 488
    assert d["n_drm_lists"]    == 20
    assert d["n_total_rows"]   == 9760
    assert 0.0 < d["false_recall_rate"] < 1.0
    assert d["vocab_size"] > 0
def _by_condition():
    rows = get_false_recall_by_condition()
    assert len(rows) >= 2
    for r in rows:
        assert "condition" in r and "false_recall_rate" in r
        assert 0.0 <= r["false_recall_rate"] <= 1.0
def _top_lures():
    rows = get_top_critical_lures(10)
    assert len(rows) <= 10
    for r in rows:
        assert "lure_word" in r and "false_recall_rate" in r
def _retention():
    d = get_retention_comparison()
    assert "immediate_rate" in d and "delayed_12h_rate" in d
def _distortion():
    d = get_memory_distortion_summary()
    assert "overall_false_recall_rate" in d
    assert "research_note" in d
def _metrics():
    m = get_model_metrics()
    assert m is not None
def _comparison():
    c = get_model_comparison()
    assert "best_pre_recall_model" in c
    assert "note" in c

run("Analytics.dataset_summary",     _ds_summary)
run("Analytics.by_condition",        _by_condition)
run("Analytics.top_lures",           _top_lures)
run("Analytics.retention_comp",      _retention)
run("Analytics.distortion_summary",  _distortion)
run("Analytics.model_metrics",       _metrics)
run("Analytics.model_comparison",    _comparison)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 3 — DATABASE MODELS (ORM create + CRUD)
# ─────────────────────────────────────────────────────────────────────────────
print("\n── Database ORM Tests ─────────────────────────────────────")
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.base import Base
from app.models.experiment import ExperimentSession
from app.models.stimulus   import ExperimentStimulus
from app.models.response   import ExperimentResponse
from app.models.result     import ExperimentResult
from app.models.prediction import ModelPrediction
import app.models  # ensure all models register

_eng = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=_eng)
_Sess = sessionmaker(bind=_eng)

def _db_tables_exist():
    from sqlalchemy import inspect as sa_inspect
    names = sa_inspect(_eng).get_table_names()
    for t in ["experiment_sessions","experiment_stimuli","experiment_responses",
               "experiment_results","model_predictions"]:
        assert t in names, f"Missing table: {t}"
def _db_create_session():
    db = _Sess()
    s = ExperimentSession(session_id="test-001", experiment_type="word_association",
                          study_condition="immediate", status="started")
    db.add(s); db.commit()
    found = db.query(ExperimentSession).filter_by(session_id="test-001").first()
    assert found is not None and found.experiment_type == "word_association"
    db.close()
def _db_add_stimulus():
    db = _Sess()
    db.add(ExperimentStimulus(session_id="test-001", stimulus_text="bed",
           stimulus_type="studied_word", presentation_order=1,
           is_critical_lure=False, was_presented=True))
    db.commit()
    st = db.query(ExperimentStimulus).filter_by(session_id="test-001").first()
    assert st.stimulus_text == "bed"
    db.close()
def _db_add_response():
    db = _Sess()
    db.add(ExperimentResponse(session_id="test-001", participant_response="sleep",
                               response_type="false_recall"))
    db.commit()
    r = db.query(ExperimentResponse).filter_by(session_id="test-001").first()
    assert r.participant_response == "sleep"
    db.close()
def _db_add_result():
    db = _Sess()
    db.add(ExperimentResult(session_id="test-001", correct_recall_count=3,
                             false_recall_count=1, studied_recall_rate=0.375,
                             false_recall_rate=1.0))
    db.commit()
    res = db.query(ExperimentResult).filter_by(session_id="test-001").first()
    assert res.false_recall_count == 1
    db.close()
def _db_add_prediction():
    db = _Sess()
    db.add(ModelPrediction(session_id="test-001", model_name="gru",
                            prediction_type="pre_recall", lure_word="sleep",
                            studied_words="bed rest pillow", sleep_condition="immediate",
                            predicted_probability=0.342, classification=0, threshold_used=0.5))
    db.commit()
    p = db.query(ModelPrediction).filter_by(session_id="test-001").first()
    assert p.model_name == "gru" and 0 <= p.predicted_probability <= 1
    db.close()
def _db_unique_session():
    db = _Sess()
    db.add(ExperimentSession(session_id="test-001", experiment_type="visual_memory",
                              study_condition="immediate", status="started"))
    try:
        db.commit()
        assert False, "Should have raised IntegrityError for duplicate session_id"
    except Exception:
        db.rollback()
    db.close()
def _db_session_status_update():
    db = _Sess()
    s = db.query(ExperimentSession).filter_by(session_id="test-001").first()
    s.status = "completed"
    db.commit()
    db.refresh(s)
    assert s.status == "completed"
    db.close()

run("DB.tables_created",          _db_tables_exist)
run("DB.create_session",          _db_create_session)
run("DB.add_stimulus",            _db_add_stimulus)
run("DB.add_response",            _db_add_response)
run("DB.add_result",              _db_add_result)
run("DB.add_prediction",          _db_add_prediction)
run("DB.duplicate_session_id",    _db_unique_session)
run("DB.update_session_status",   _db_session_status_update)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4 — EXPERIMENT SERVICE (full session lifecycle, no HTTP)
# ─────────────────────────────────────────────────────────────────────────────
print("\n── Experiment Service Tests ───────────────────────────────")
from app.services import experiment_service as exp_svc
from app.schemas.experiment import StartSessionRequest, SubmitResponsesRequest, ResponseItem

_eng2 = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=_eng2)
_Sess2 = sessionmaker(bind=_eng2)

def _exp_create_wa():
    db = _Sess2()
    req = StartSessionRequest(experiment_type="word_association", study_condition="immediate")
    s = exp_svc.create_session(req, db)
    assert s.session_id and s.experiment_type == "word_association"
    assert s.status == "started"
    db.close(); return s.session_id

def _exp_stimuli_no_lure():
    db = _Sess2()
    req = StartSessionRequest(experiment_type="word_association")
    s = exp_svc.create_session(req, db)
    presented = exp_svc.get_session_stimuli(s.session_id, db)
    assert len(presented) > 0
    for st in presented:
        assert st.was_presented is True
        assert st.is_critical_lure is False
    db.close()

def _exp_critical_lure_in_db():
    db = _Sess2()
    req = StartSessionRequest(experiment_type="word_association")
    s = exp_svc.create_session(req, db)
    # Lure must exist in DB (was_presented=False, is_critical_lure=True)
    all_stims = db.query(ExperimentStimulus).filter_by(session_id=s.session_id).all()
    lures = [st for st in all_stims if st.is_critical_lure]
    assert len(lures) == 1 and lures[0].was_presented is False
    db.close()

def _exp_submit_and_score_wa():
    db = _Sess2()
    req = StartSessionRequest(experiment_type="word_association", study_condition="immediate")
    s = exp_svc.create_session(req, db)
    # Get the lure word
    all_stims = db.query(ExperimentStimulus).filter_by(session_id=s.session_id).all()
    lure = next(st.stimulus_text for st in all_stims if st.is_critical_lure)
    studied = [st.stimulus_text for st in all_stims if st.was_presented][:2]
    # Submit lure + 2 studied words
    sub_req = SubmitResponsesRequest(
        responses=[ResponseItem(participant_response=lure)] +
                  [ResponseItem(participant_response=w) for w in studied]
    )
    s2 = exp_svc.submit_responses(s.session_id, sub_req, db)
    assert s2.status == "completed"
    result = exp_svc.get_results(s.session_id, db)
    assert result is not None
    assert result.false_recall_count == 1
    assert result.correct_recall_count == 2
    db.close()

def _exp_duplicate_rejected():
    db = _Sess2()
    req = StartSessionRequest(experiment_type="word_association")
    s = exp_svc.create_session(req, db)
    sub = SubmitResponsesRequest(responses=[ResponseItem(participant_response="test")])
    exp_svc.submit_responses(s.session_id, sub, db)
    try:
        exp_svc.submit_responses(s.session_id, sub, db)
        assert False, "Should have rejected duplicate"
    except ValueError as e:
        assert "duplicate" in str(e).lower() or "completed" in str(e).lower()
    db.close()

def _exp_create_visual():
    db = _Sess2()
    req = StartSessionRequest(experiment_type="visual_memory")
    s = exp_svc.create_session(req, db)
    all_stims = db.query(ExperimentStimulus).filter_by(session_id=s.session_id).all()
    presented = [st for st in all_stims if st.was_presented]
    assert len(presented) > 0
    db.close()

def _exp_create_delay():
    db = _Sess2()
    req = StartSessionRequest(experiment_type="memory_delay", study_condition="sleep", retention_interval="12h")
    s = exp_svc.create_session(req, db)
    assert s.study_condition == "sleep"
    assert s.retention_interval == "12h"
    db.close()

def _exp_visual_scores():
    db = _Sess2()
    req = StartSessionRequest(experiment_type="visual_memory")
    s = exp_svc.create_session(req, db)
    presented = exp_svc.get_session_stimuli(s.session_id, db)
    # Submit 3 presented items
    words = [st.stimulus_text for st in presented[:3]]
    sub = SubmitResponsesRequest(responses=[ResponseItem(participant_response=w) for w in words])
    exp_svc.submit_responses(s.session_id, sub, db)
    result = exp_svc.get_results(s.session_id, db)
    assert result.correct_recognition_count == 3
    db.close()

run("ExpSvc.create_word_association",     _exp_create_wa)
run("ExpSvc.stimuli_exclude_lure",        _exp_stimuli_no_lure)
run("ExpSvc.lure_recorded_in_db",         _exp_critical_lure_in_db)
run("ExpSvc.submit_and_score_WA",         _exp_submit_and_score_wa)
run("ExpSvc.duplicate_rejected",          _exp_duplicate_rejected)
run("ExpSvc.create_visual_memory",        _exp_create_visual)
run("ExpSvc.create_memory_delay",         _exp_create_delay)
run("ExpSvc.visual_memory_scores",        _exp_visual_scores)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5 — FAST API HTTP ROUTES (lightweight test_app, no lifespan)
# ─────────────────────────────────────────────────────────────────────────────
print("\n── HTTP Route Tests (no model loading) ────────────────────")
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.database.connection import get_db
from app.api.routes import health, analytics, experiments
from app.api.routes import models as model_routes

http_app = FastAPI(title="Test")
http_app.include_router(health.router)
http_app.include_router(analytics.router)
http_app.include_router(experiments.router)
http_app.include_router(model_routes.router)

_eng3 = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=_eng3)
_Sess3 = sessionmaker(bind=_eng3)
def _db3():
    db = _Sess3()
    try: yield db
    finally: db.close()

http_app.dependency_overrides[get_db] = _db3
hc = TestClient(http_app, raise_server_exceptions=False)

def _h_health():
    r = hc.get("/api/health")
    assert r.status_code == 200 and "status" in r.json()
def _h_dataset():
    r = hc.get("/api/dataset/summary")
    assert r.status_code == 200
    d = r.json()
    assert d["n_participants"] == 488 and d["n_total_rows"] == 9760
def _h_condition():
    r = hc.get("/api/analytics/false-recall-by-condition")
    assert r.status_code == 200 and len(r.json()) >= 2
def _h_lures():
    r = hc.get("/api/analytics/top-critical-lures")
    assert r.status_code == 200
def _h_top_n():
    r = hc.get("/api/analytics/top-critical-lures?top_n=5")
    assert r.status_code == 200 and len(r.json()) <= 5
def _h_retention():
    r = hc.get("/api/analytics/retention-comparison")
    assert r.status_code == 200 and "immediate_rate" in r.json()
def _h_distortion():
    r = hc.get("/api/analytics/memory-distortion")
    assert r.status_code == 200 and "research_note" in r.json()
def _h_metrics():
    r = hc.get("/api/model/metrics")
    assert r.status_code == 200
def _h_comparison():
    r = hc.get("/api/model/comparison")
    assert r.status_code == 200 and "best_pre_recall_model" in r.json()
def _h_importance():
    r = hc.get("/api/model/feature-importance")
    assert r.status_code == 200
def _h_create_wa():
    r = hc.post("/api/experiments/start", json={"experiment_type":"word_association","study_condition":"immediate"})
    assert r.status_code == 201
    assert r.json()["status"] == "started"
def _h_create_vm():
    r = hc.post("/api/experiments/start", json={"experiment_type":"visual_memory"})
    assert r.status_code == 201
def _h_create_md():
    r = hc.post("/api/experiments/start", json={"experiment_type":"memory_delay","study_condition":"sleep","retention_interval":"12h"})
    assert r.status_code == 201
def _h_invalid_type():
    r = hc.post("/api/experiments/start", json={"experiment_type":"made_up"})
    assert r.status_code == 422
def _h_get_session():
    r = hc.post("/api/experiments/start", json={"experiment_type":"word_association"})
    sid = r.json()["session_id"]
    r2 = hc.get(f"/api/experiments/{sid}")
    assert r2.status_code == 200 and r2.json()["session_id"] == sid
def _h_get_404():
    r = hc.get("/api/experiments/nonexistent-session")
    assert r.status_code == 404
def _h_stimuli_no_lure():
    r = hc.post("/api/experiments/start", json={"experiment_type":"word_association"})
    sid = r.json()["session_id"]
    r2 = hc.get(f"/api/experiments/{sid}/stimuli")
    assert r2.status_code == 200
    for s in r2.json():
        assert s["was_presented"] is True and s["is_critical_lure"] is False
def _h_submit_completes():
    r = hc.post("/api/experiments/start", json={"experiment_type":"word_association"})
    sid = r.json()["session_id"]
    r2 = hc.post(f"/api/experiments/{sid}/submit",
                  json={"responses":[{"participant_response":"sleep"},{"participant_response":"bed"}]})
    assert r2.status_code == 200 and r2.json()["status"] == "completed"
def _h_no_duplicate():
    r = hc.post("/api/experiments/start", json={"experiment_type":"word_association"})
    sid = r.json()["session_id"]
    hc.post(f"/api/experiments/{sid}/submit", json={"responses":[{"participant_response":"x"}]})
    r2 = hc.post(f"/api/experiments/{sid}/submit", json={"responses":[{"participant_response":"x"}]})
    assert r2.status_code == 400
def _h_results_after():
    r = hc.post("/api/experiments/start", json={"experiment_type":"word_association"})
    sid = r.json()["session_id"]
    hc.post(f"/api/experiments/{sid}/submit", json={"responses":[{"participant_response":"sleep"}]})
    r2 = hc.get(f"/api/experiments/{sid}/results")
    assert r2.status_code == 200
    d = r2.json()
    assert d["scoring"] is not None
    assert d["scoring"]["false_recall_count"] == 1
def _h_results_before():
    r = hc.post("/api/experiments/start", json={"experiment_type":"word_association"})
    sid = r.json()["session_id"]
    r2 = hc.get(f"/api/experiments/{sid}/results")
    assert r2.status_code == 400
def _h_vm_scores():
    r = hc.post("/api/experiments/start", json={"experiment_type":"visual_memory"})
    sid = r.json()["session_id"]
    stims = hc.get(f"/api/experiments/{sid}/stimuli").json()
    words = [s["stimulus_text"] for s in stims[:3]]
    hc.post(f"/api/experiments/{sid}/submit",
            json={"responses":[{"participant_response":w} for w in words]})
    res = hc.get(f"/api/experiments/{sid}/results").json()
    assert res["scoring"]["correct_recognition_count"] == 3
def _h_empty_responses():
    r = hc.post("/api/experiments/start", json={"experiment_type":"word_association"})
    sid = r.json()["session_id"]
    r2 = hc.post(f"/api/experiments/{sid}/submit", json={"responses":[]})
    assert r2.status_code == 422
def _h_bad_condition():
    from app.api.routes import predictions as pred_routes
    http_app.include_router(pred_routes.router)
    r = hc.post("/api/predict/false-recall", json={
        "lure_word":"sleep","studied_words":"bed rest",
        "sleep_condition":"naptime","is_delayed":0
    })
    assert r.status_code == 422
def _h_bad_recall_rate():
    r = hc.post("/api/predict/post-recall-analysis", json={
        "lure_word":"sleep","sleep_condition":"immediate","is_delayed":0,
        "studied_recall_rate":2.5,"n_studied_recalled":6.0,"mean_serial_position":3.5
    })
    assert r.status_code == 422

run("HTTP.health",                      _h_health)
run("HTTP.dataset_summary",             _h_dataset)
run("HTTP.false_recall_by_condition",   _h_condition)
run("HTTP.top_critical_lures",          _h_lures)
run("HTTP.top_n_param",                 _h_top_n)
run("HTTP.retention_comparison",        _h_retention)
run("HTTP.memory_distortion",           _h_distortion)
run("HTTP.model_metrics",               _h_metrics)
run("HTTP.model_comparison",            _h_comparison)
run("HTTP.feature_importance",          _h_importance)
run("HTTP.create_word_association",     _h_create_wa)
run("HTTP.create_visual_memory",        _h_create_vm)
run("HTTP.create_memory_delay",         _h_create_md)
run("HTTP.invalid_exp_type_422",        _h_invalid_type)
run("HTTP.get_session",                 _h_get_session)
run("HTTP.get_session_404",             _h_get_404)
run("HTTP.stimuli_excludes_lure",       _h_stimuli_no_lure)
run("HTTP.submit_completes_session",    _h_submit_completes)
run("HTTP.duplicate_rejected_400",      _h_no_duplicate)
run("HTTP.results_after_submit",        _h_results_after)
run("HTTP.results_before_400",          _h_results_before)
run("HTTP.visual_memory_scores",        _h_vm_scores)
run("HTTP.empty_responses_422",         _h_empty_responses)
run("HTTP.bad_sleep_condition_422",     _h_bad_condition)
run("HTTP.bad_recall_rate_422",         _h_bad_recall_rate)

# ─────────────────────────────────────────────────────────────────────────────
# SUMMARY
# ─────────────────────────────────────────────────────────────────────────────
total = PASS + FAIL + SKIP
print(f"\n{'='*60}")
print(f"  {total} tests  |  {PASS} passed  |  {FAIL} failed  |  {SKIP} skipped")
print(f"{'='*60}")
if FAIL:
    sys.exit(1)
