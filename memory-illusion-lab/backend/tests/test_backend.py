"""
Memory Illusion Lab — Backend Test Suite (Phase 3)
==================================================

Comprehensive unit and integration tests covering:
1.  Application health.
2.  Database connectivity.
3.  Model loading & artifact integrity.
4.  Model inference (GRU pre-recall & RF post-recall).
5.  Input validation & error handling.
6.  Experiment creation (all 3 paradigms).
7.  Response submission & duplicate prevention.
8.  Experiment scoring (independent logic per paradigm).
9.  False-memory classification.
10. Analytics endpoints (loaded from real artifacts).
11. Session result retrieval.
12. Invalid requests & edge cases.
"""
from __future__ import annotations
import sys
import os
from pathlib import Path

_BACKEND  = Path(__file__).resolve().parent.parent
_PROJECT  = _BACKEND.parent
_ML_TRAIN = _PROJECT / "ml" / "training"
sys.path.insert(0, str(_BACKEND))
sys.path.insert(0, str(_ML_TRAIN))

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.base import Base
import app.models

from app.database.connection import check_connection
from app.services.scoring_service import (
    score_word_association,
    score_visual_memory,
    score_memory_delay,
)
from app.services.model_service import (
    _load_word2idx,
    _load_drm_wordlists,
    _load_dataset_stats,
    _load_model_metrics,
    _encode_sequence,
    _condition_to_code,
    get_lure_word_encoding,
    predict_pre_recall_gru,
    predict_post_recall_rf,
)
from app.schemas.experiment import (
    StartSessionRequest,
    SubmitResponsesRequest,
    ResponseItem,
)
from app.schemas.prediction import (
    PreRecallPredictionRequest,
    PostRecallAnalysisRequest,
)
from app.api.routes.health import health_check
from app.api.routes.analytics import (
    dataset_summary,
    false_recall_by_condition,
    top_critical_lures,
    retention_comparison,
    memory_distortion,
)
from app.api.routes.models import (
    model_metrics,
    model_comparison,
    feature_importance,
)
from app.api.routes.predictions import (
    predict_false_recall,
    post_recall_analysis,
    get_drm_lists,
)
from app.api.routes.experiments import (
    start_experiment,
    get_session,
    get_stimuli,
    submit_responses,
    get_results,
)

PASS = FAIL = 0


def record(name: str, passed: bool, detail: str = ""):
    global PASS, FAIL
    if passed:
        print(f"  PASS  {name}")
        PASS += 1
    else:
        print(f"  FAIL  {name} - {detail}")
        FAIL += 1


def run_all_tests():
    global PASS, FAIL
    print("\n" + "=" * 65)
    print("Memory Illusion Lab — Phase 3 Test Suite")
    print("=" * 65 + "\n")

    # Setup in-memory test DB
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionMaker = sessionmaker(bind=engine)
    db = SessionMaker()

    # ---------------------------------------------------------
    # 1. Application Health
    # ---------------------------------------------------------
    print("--- 1. Application Health ---")
    h = health_check(db)
    record("Health status OK", h.get("status") == "ok")
    record("Health database connected", h.get("database") == "connected")
    record("Health app name matches", "Memory Illusion Lab" in h.get("app", ""))

    # ---------------------------------------------------------
    # 2. Database Connectivity
    # ---------------------------------------------------------
    print("\n--- 2. Database Connectivity ---")
    record("check_connection() returns True", check_connection() is True)
    from sqlalchemy import inspect as sa_inspect
    table_names = sa_inspect(engine).get_table_names()
    for t in [
        "experiment_sessions",
        "experiment_stimuli",
        "experiment_responses",
        "experiment_results",
        "model_predictions",
    ]:
        record(f"Table exists: {t}", t in table_names)

    # ---------------------------------------------------------
    # 3. Model Loading & Artifact Integrity
    # ---------------------------------------------------------
    print("\n--- 3. Model Loading & Artifacts ---")
    w2i = _load_word2idx()
    record("word2idx loaded and populated", isinstance(w2i, dict) and len(w2i) > 100)
    record("word2idx has <PAD> token", "<PAD>" in w2i)
    record("word2idx has <UNK> token", "<UNK>" in w2i)

    drm_lists = _load_drm_wordlists()
    record("20 DRM lists loaded", len(drm_lists) == 20)
    sample_lure = list(drm_lists.keys())[0]
    record("DRM list has 8 words", len(drm_lists[sample_lure]) == 8)

    stats = _load_dataset_stats()
    record("dataset_stats n_participants is 488", stats.get("n_participants") == 488)
    record("dataset_stats n_total_rows is 9760", stats.get("n_total_rows") == 9760)

    # ---------------------------------------------------------
    # 4. Model Inference
    # ---------------------------------------------------------
    print("\n--- 4. Model Inference ---")
    studied_sample = "bed rest pillow dream awake tired night comfort"
    pred1 = predict_pre_recall_gru(studied_sample, "immediate", 0)
    pred2 = predict_pre_recall_gru(studied_sample, "immediate", 0)
    record("GRU outputs valid probability (0 to 1)", 0.0 <= pred1["predicted_probability"] <= 1.0)
    record("GRU pre-recall classification is binary", pred1["classification"] in (0, 1))
    record("GRU inference is reproducible for identical inputs", pred1["predicted_probability"] == pred2["predicted_probability"])
    record("GRU output contains research disclaimer", "disclaimer" in pred1 and len(pred1["disclaimer"]) > 15)

    rf_post = predict_post_recall_rf(
        lure_word_enc=get_lure_word_encoding("sleep"),
        sleep_condition_code=0,
        is_delayed=0,
        studied_recall_rate=0.75,
        n_studied_recalled=6.0,
        mean_serial_position=3.5,
    )
    record("RF post-recall probability in range", 0.0 <= rf_post["predicted_probability"] <= 1.0)
    record("RF post-recall tagged as post_recall", rf_post["prediction_type"] == "post_recall")
    record("RF post-recall disclaimer contains retrospective notice", "POST-RECALL" in rf_post["disclaimer"].upper())

    # ---------------------------------------------------------
    # 5. Input Validation
    # ---------------------------------------------------------
    print("\n--- 5. Input Validation ---")
    from pydantic import ValidationError

    def check_invalid_condition():
        try:
            PreRecallPredictionRequest(
                lure_word="sleep",
                studied_words="bed rest",
                sleep_condition="naptime",  # invalid
                is_delayed=0,
            )
            return False
        except ValidationError:
            return True

    def check_invalid_recall_rate():
        try:
            PostRecallAnalysisRequest(
                lure_word="sleep",
                sleep_condition="immediate",
                is_delayed=0,
                studied_recall_rate=1.8,  # > 1.0
                n_studied_recalled=5.0,
                mean_serial_position=2.0,
            )
            return False
        except ValidationError:
            return True

    def check_invalid_exp_type():
        try:
            StartSessionRequest(experiment_type="unknown_paradigm")
            return False
        except ValidationError:
            return True

    record("Pydantic rejects invalid sleep condition", check_invalid_condition())
    record("Pydantic rejects out-of-range recall rate (>1.0)", check_invalid_recall_rate())
    record("Pydantic rejects unknown experiment type", check_invalid_exp_type())

    # ---------------------------------------------------------
    # 6. Experiment Creation (3 Paradigms)
    # ---------------------------------------------------------
    print("\n--- 6. Experiment Creation ---")
    s_wa = start_experiment(StartSessionRequest(experiment_type="word_association", study_condition="immediate"), db)
    record("Word association session created", s_wa.session_id is not None and s_wa.status == "started")

    s_vm = start_experiment(StartSessionRequest(experiment_type="visual_memory"), db)
    record("Visual memory session created", s_vm.session_id is not None)

    s_md = start_experiment(StartSessionRequest(experiment_type="memory_delay", study_condition="sleep", retention_interval="12h"), db)
    record("Memory delay session created", s_md.retention_interval == "12h")

    # Stimuli verification: Critical lures are NEVER presented
    stims = get_stimuli(s_wa.session_id, db)
    record("Presented stimuli returned", len(stims) > 0)
    record("Critical lure was NEVER presented in study set", all(st.is_critical_lure is False and st.was_presented is True for st in stims))

    # ---------------------------------------------------------
    # 7. Response Submission & Duplicate Prevention
    # ---------------------------------------------------------
    print("\n--- 7. Response Submission & Duplicates ---")
    sub_payload = SubmitResponsesRequest(responses=[
        ResponseItem(participant_response="sleep"),
        ResponseItem(participant_response=stims[0].stimulus_text),
    ])
    completed_s = submit_responses(s_wa.session_id, sub_payload, db)
    record("Submission completes experiment session", completed_s.status == "completed")

    duplicate_caught = False
    try:
        from fastapi import HTTPException
        submit_responses(s_wa.session_id, sub_payload, db)
    except (ValueError, HTTPException):
        duplicate_caught = True
    record("Duplicate submission correctly rejected", duplicate_caught)

    # ---------------------------------------------------------
    # 8. Experiment Scoring (Independent Logics)
    # ---------------------------------------------------------
    print("\n--- 8. Experiment Scoring Logic ---")
    studied_words = ["bed", "rest", "pillow", "dream", "awake", "tired", "night", "comfort"]
    lure_word = "sleep"

    sc_wa = score_word_association(["bed", "sleep", "banana"], studied_words, lure_word)
    record("WA score: 1 correct recall", sc_wa.correct_recall_count == 1)
    record("WA score: 1 false recall (lure)", sc_wa.false_recall_count == 1)
    record("WA score: 1 intrusion (unrelated)", sc_wa.intrusion_count == 1)
    record("WA score: 7 omissions", sc_wa.omission_count == 7)

    # Visual scoring
    sc_vm = score_visual_memory(
        responses=["apple", "balloon"],
        presented_items=["apple", "bicycle", "camera"],
        distractor_items=["balloon", "candle", "clock"],
    )
    record("VM score: 1 correct recognition", sc_vm.correct_recognition_count == 1)
    record("VM score: 1 false recognition", sc_vm.false_recognition_count == 1)
    record("VM score: 2 misses", sc_vm.miss_count == 2)

    # Delay scoring
    sc_md = score_memory_delay(
        responses=["doctor", "nurse", "orange"],
        target_words=["doctor", "nurse", "hospital", "medicine"],
    )
    record("MD score: 2 correct recalls", sc_md.correct_recall_count == 2)
    record("MD score: 1 intrusion", sc_md.false_recall_count == 1)

    # ---------------------------------------------------------
    # 9. False Memory Classification
    # ---------------------------------------------------------
    print("\n--- 9. False Memory Classification ---")
    gru_req = PreRecallPredictionRequest(
        lure_word="sleep",
        studied_words="bed rest pillow dream awake tired night comfort",
        sleep_condition="immediate",
        is_delayed=0,
    )
    pred_res = predict_false_recall(gru_req, db)
    record("Prediction threshold matches validation selection (0.5031)", pred_res["threshold_used"] == 0.5031)
    expected_class = int(pred_res["predicted_probability"] >= 0.5031)
    record("Classification strictly follows threshold rule", pred_res["classification"] == expected_class)

    # ---------------------------------------------------------
    # 10. Analytics Endpoints
    # ---------------------------------------------------------
    print("\n--- 10. Analytics Endpoints ---")
    sum_data = dataset_summary()
    record("Dataset summary 488 participants", sum_data["n_participants"] == 488)
    record("Dataset summary 9760 rows", sum_data["n_total_rows"] == 9760)
    record("Dataset summary reports OSF DOI", "10.5334/jopd.98" in sum_data["doi"])

    cond_data = false_recall_by_condition()
    record("Condition stats cover immediate, wake, sleep", len(cond_data) >= 3)

    top_l = top_critical_lures(5)
    record("Top critical lures returns top 5", len(top_l) == 5)
    record("Top lure rate in range [0, 1]", 0.0 <= top_l[0]["false_recall_rate"] <= 1.0)

    ret_comp = retention_comparison()
    record("Retention comparison has immediate and delayed rates", "immediate_rate" in ret_comp and "delayed_12h_rate" in ret_comp)

    dist_data = memory_distortion()
    record("Memory distortion reports serial position correlation", "serial_position_correlation" in dist_data)

    m_metrics = model_metrics()
    record("Model metrics list populated from artifacts", len(m_metrics) >= 3)

    m_comp = model_comparison()
    record("Comparison notes GRU is best pre-recall", "GRU" in m_comp.get("best_pre_recall_model", ""))

    f_imp = feature_importance()
    record("Feature importance contains RF metrics", "post_recall_features" in f_imp)

    # ---------------------------------------------------------
    # 11. Session Result Retrieval
    # ---------------------------------------------------------
    print("\n--- 11. Session Result Retrieval ---")
    res_payload = get_results(s_wa.session_id, db)
    record("Session result scoring present", res_payload["scoring"] is not None)
    record("Session result contains ML predictions", len(res_payload["ml_predictions"]) > 0)
    record("Prediction model name is gru", res_payload["ml_predictions"][0]["model_name"] == "gru")

    # ---------------------------------------------------------
    # 12. Invalid Requests & Edge Cases
    # ---------------------------------------------------------
    print("\n--- 12. Invalid Requests & Edge Cases ---")
    from fastapi import HTTPException

    def test_nonexistent_session():
        try:
            get_session("non-existent-uuid-12345", db)
            return False
        except HTTPException as e:
            return e.status_code == 404

    def test_results_before_submit():
        s_unfin = start_experiment(StartSessionRequest(experiment_type="word_association"), db)
        try:
            get_results(s_unfin.session_id, db)
            return False
        except HTTPException as e:
            return e.status_code == 400

    record("Nonexistent session returns 404", test_nonexistent_session())
    record("Retrieving results before submission returns 400", test_results_before_submit())

    total = PASS + FAIL
    print("\n" + "=" * 65)
    print(f"Results: {total} tests ran | {PASS} passed | {FAIL} failed")
    print("=" * 65)
    if FAIL > 0:
        sys.exit(1)


if __name__ == "__main__":
    run_all_tests()
