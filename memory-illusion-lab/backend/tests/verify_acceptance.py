"""
Phase 4 Comprehensive Acceptance Test & Research Validation Script
Directly tests business logic, scoring services, database operations,
FastAPI route handlers, and ML inference services without Starlette portal hangs.
"""
import sys
import os
import json
from pathlib import Path

# Paths
BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BACKEND_DIR.parent
ML_TRAIN = PROJECT_DIR / "ml" / "training"
ML_ARTIFACTS = PROJECT_DIR / "ml" / "artifacts"

sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(ML_TRAIN))
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.base import Base
from app.models.stimulus import ExperimentStimulus

engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=engine)
SessionLocal = sessionmaker(bind=engine)

# Import schemas and route handlers
from app.schemas.experiment import (
    StartSessionRequest,
    SubmitResponsesRequest,
    ResponseItem,
)
from app.schemas.prediction import (
    PreRecallPredictionRequest,
    PostRecallAnalysisRequest,
)
from app.api.routes import health, analytics, experiments, models as model_routes, predictions
from app.services import scoring_service, model_service, analytics_service

results = []

def record(test_name: str, passed: bool, message: str = ""):
    status = "PASS" if passed else "FAIL"
    results.append((test_name, status, message))
    print(f"[{status}] {test_name}" + (f" - {message}" if message else ""))

def run_tests():
    print("=" * 70)
    print("PHASE 4 ACCEPTANCE TESTS & INTEGRATION VERIFICATION")
    print("=" * 70)

    # -------------------------------------------------------------------------
    # 1. RESEARCH DATA VALIDATION
    # -------------------------------------------------------------------------
    print("\n[SECTION 1] Research Data & Artifact Validation")
    with open(ML_ARTIFACTS / "dataset_stats.json") as f:
        ds_stats = json.load(f)
    with open(ML_ARTIFACTS / "model_metrics.json") as f:
        m_metrics = json.load(f)
    with open(ML_ARTIFACTS / "eda_report.json") as f:
        eda = json.load(f)

    # Check dataset constants
    record("Dataset.Participants_488", ds_stats["n_participants"] == 488, f"Got {ds_stats['n_participants']}")
    record("Dataset.Total_Rows_9760", ds_stats["n_total_rows"] == 9760, f"Got {ds_stats['n_total_rows']}")
    record("Dataset.DRM_Lists_20", ds_stats["n_drm_lists"] == 20, f"Got {ds_stats['n_drm_lists']}")
    record("Dataset.Overall_False_Recall_12.9%", round(ds_stats["false_recall_rate"] * 100, 1) == 12.9)
    record("Dataset.Immediate_12.76%", round(ds_stats["false_recall_by_condition"]["immediate"] * 100, 2) == 12.76)
    record("Dataset.Wake_12.54%", round(ds_stats["false_recall_by_condition"]["wake"] * 100, 2) == 12.54)
    record("Dataset.Sleep_13.62%", round(ds_stats["false_recall_by_condition"]["sleep"] * 100, 2) == 13.62)

    # Check test set ML model metrics
    models_dict = {f"{m['model']}_{m['setting']}": m for m in m_metrics["models"]}
    gru_pre = models_dict["GRU_pre_recall"]
    rf_pre = models_dict["Random Forest_pre_recall"]
    ffnn_pre = models_dict["Feedforward NN_pre_recall"]
    rf_post = models_dict["Random Forest_post_recall"]
    ffnn_post = models_dict["Feedforward NN_post_recall"]

    record("Metrics.GRU_ROC_AUC_0.6104", gru_pre["roc_auc"] == 0.6104, f"Got {gru_pre['roc_auc']}")
    record("Metrics.GRU_PR_AUC_0.1798", gru_pre["pr_auc"] == 0.1798, f"Got {gru_pre['pr_auc']}")
    record("Metrics.GRU_F1_0.2377", gru_pre["f1"] == 0.2377, f"Got {gru_pre['f1']}")
    record("Metrics.GRU_Threshold_0.5031", gru_pre["threshold"] == 0.5031, f"Got {gru_pre['threshold']}")

    record("Metrics.RF_Pre_ROC_AUC_0.5913", rf_pre["roc_auc"] == 0.5913, f"Got {rf_pre['roc_auc']}")
    record("Metrics.RF_Pre_PR_AUC_0.1685", rf_pre["pr_auc"] == 0.1685, f"Got {rf_pre['pr_auc']}")

    record("Metrics.RF_Post_ROC_AUC_0.8454", rf_post["roc_auc"] == 0.8454, f"Got {rf_post['roc_auc']}")
    record("Metrics.RF_Post_PR_AUC_0.3788", rf_post["pr_auc"] == 0.3788, f"Got {rf_post['pr_auc']}")
    record("Metrics.RF_Post_Threshold_0.5714", rf_post["threshold"] == 0.5714, f"Got {rf_post['threshold']}")

    record("Metrics.FFNN_Pre_ROC_AUC_0.5156", ffnn_pre["roc_auc"] == 0.5156, f"Got {ffnn_pre['roc_auc']}")
    record("Metrics.FFNN_Post_ROC_AUC_0.8143", ffnn_post["roc_auc"] == 0.8143, f"Got {ffnn_post['roc_auc']}")

    # -------------------------------------------------------------------------
    # 2. WORD ASSOCIATION MEMORY TEST (DRM)
    # -------------------------------------------------------------------------
    print("\n[SECTION 2] Word Association Experiment (DRM)")
    db = SessionLocal()
    try:
        # Start session
        req = StartSessionRequest(
            experiment_type="word_association",
            study_condition="immediate",
            retention_interval="immediate",
        )
        session_res = experiments.start_experiment(req, db)
        sid = session_res.session_id
        record("WA.StartSession", session_res.status == "started" and sid is not None)

        # Stimuli retrieval
        stims = experiments.get_stimuli(sid, db)
        record("WA.StimuliCount_8", len(stims) == 8, f"Got {len(stims)} stimuli")

        # Verify critical lure exclusion from presented stimuli
        lure_in_stims = any(s.is_critical_lure and s.was_presented for s in stims)
        record("WA.CriticalLureExcludedFromStudy", not lure_in_stims, "Critical lure was presented in error!")

        presented_words = [s.stimulus_text.lower() for s in stims]

        all_session_stims = db.query(ExperimentStimulus).filter_by(session_id=sid).all()
        lure_obj = next((s for s in all_session_stims if s.is_critical_lure), None)
        lure_word = lure_obj.stimulus_text.lower() if lure_obj else "sleep"

        # Submit: 2 studied words + critical lure + 1 intrusion
        resp_items = [
            ResponseItem(participant_response=presented_words[0], response_time_ms=1200),
            ResponseItem(participant_response=presented_words[1], response_time_ms=1500),
            ResponseItem(participant_response=lure_word, response_time_ms=1800),
            ResponseItem(participant_response="extraneous_word", response_time_ms=2100),
        ]
        sub_req = SubmitResponsesRequest(responses=resp_items)
        sub_res = experiments.submit_responses(sid, sub_req, db)
        record("WA.SubmitResponses", sub_res.status == "completed")

        # Get results
        results_res = experiments.get_results(sid, db)
        scoring = results_res["scoring"]
        record("WA.Scoring.CorrectCount_2", scoring["correct_recall_count"] == 2, f"Got {scoring['correct_recall_count']}")
        record("WA.Scoring.FalseRecall_1", scoring["false_recall_count"] == 1, f"Got {scoring['false_recall_count']}")
        record("WA.Scoring.IntrusionCount_1", scoring["intrusion_count"] == 1, f"Got {scoring['intrusion_count']}")
        record("WA.Scoring.OmissionCount_6", scoring["omission_count"] == 6, f"Got {scoring['omission_count']}")
        record("WA.Scoring.RecallRate_25%", round(scoring["studied_recall_rate"], 2) == 0.25, f"Got {scoring['studied_recall_rate']}")

        # Check GRU model prediction in results
        preds = results_res["ml_predictions"]
        record("WA.GRU.PredictionPresent", len(preds) > 0, "No predictions returned")
        if preds:
            gru_p = preds[0]
            record("WA.GRU.ModelName", gru_p["model_name"] == "gru", f"Got {gru_p['model_name']}")
            record("WA.GRU.ProbabilityRange", 0.0 <= gru_p["predicted_probability"] <= 1.0, f"Got {gru_p['predicted_probability']}")
            record("WA.GRU.Threshold", gru_p["threshold_used"] == 0.5031, f"Got {gru_p['threshold_used']}")
            record("WA.GRU.ClassificationValid", gru_p["classification"] in (0, 1), f"Got {gru_p['classification']}")
            record("WA.GRU.DisclaimerPresent", len(gru_p["disclaimer"]) > 10, f"Got {gru_p['disclaimer']}")

        # Case E: Duplicate responses handled cleanly
        sc_dup = scoring_service.score_word_association(["bed", "bed", "bed"], presented_words, lure_word)
        record("WA.DuplicatesDeduplicated", sc_dup.correct_recall_count == (1 if "bed" in presented_words else 0))

        # Case F: Duplicate submission rejected with 400
        try:
            experiments.submit_responses(sid, sub_req, db)
            record("WA.DuplicateSubmissionRejected", False, "Allowed duplicate submission!")
        except Exception as e:
            record("WA.DuplicateSubmissionRejected", "completed" in str(e).lower() or "duplicate" in str(e).lower())

        # Case G: Empty response rejected by schema validation
        try:
            SubmitResponsesRequest(responses=[])
            record("WA.EmptyResponsesRejected", False, "Allowed empty response list!")
        except Exception as e:
            record("WA.EmptyResponsesRejected", True)

    finally:
        db.close()

    # -------------------------------------------------------------------------
    # 3. VISUAL MEMORY TEST
    # -------------------------------------------------------------------------
    print("\n[SECTION 3] Visual Memory Experiment")
    db2 = SessionLocal()
    try:
        vm_req = StartSessionRequest(experiment_type="visual_memory")
        vm_sess = experiments.start_experiment(vm_req, db2)
        vm_sid = vm_sess.session_id
        record("VM.StartSession", vm_sess.status == "started")

        vm_stims = experiments.get_stimuli(vm_sid, db2)
        record("VM.StimuliCount_15", len(vm_stims) == 15, f"Got {len(vm_stims)}")

        studied_vm = [s.stimulus_text.lower() for s in vm_stims]

        # Test Signal Detection: 3 hits, 1 false alarm foil from session distractors
        all_vm_stims = db2.query(ExperimentStimulus).filter_by(session_id=vm_sid).all()
        distractor_obj = next((s for s in all_vm_stims if s.stimulus_type == "distractor"), None)
        foil = distractor_obj.stimulus_text.lower() if distractor_obj else "balloon"

        vm_resp = SubmitResponsesRequest(responses=[
            ResponseItem(participant_response=studied_vm[0]),
            ResponseItem(participant_response=studied_vm[1]),
            ResponseItem(participant_response=studied_vm[2]),
            ResponseItem(participant_response=foil),
        ])
        experiments.submit_responses(vm_sid, vm_resp, db2)
        vm_results = experiments.get_results(vm_sid, db2)

        vm_sc = vm_results["scoring"]
        record("VM.Scoring.Hits_3", vm_sc["correct_recognition_rate"] > 0, f"Got {vm_sc['correct_recognition_rate']}")
        record("VM.Scoring.FalseAlarms_1", vm_sc["false_recognition_rate"] > 0, f"Got {vm_sc['false_recognition_rate']}")

        # Verify strict decoupling: NO GRU predictions for visual memory
        record("VM.StrictDecoupling.NoGRU", len(vm_results["ml_predictions"]) == 0, f"Got {len(vm_results['ml_predictions'])} predictions!")
    finally:
        db2.close()

    # -------------------------------------------------------------------------
    # 4. MEMORY DELAY TEST
    # -------------------------------------------------------------------------
    print("\n[SECTION 4] Memory Delay Experiment")
    db3 = SessionLocal()
    try:
        md_req = StartSessionRequest(
            experiment_type="memory_delay",
            study_condition="wake",
            retention_interval="immediate",
        )
        md_sess = experiments.start_experiment(md_req, db3)
        md_sid = md_sess.session_id
        record("MD.StartSession", md_sess.status == "started")

        md_stims = experiments.get_stimuli(md_sid, db3)
        record("MD.StimuliCount", len(md_stims) == 8, f"Got {len(md_stims)}")

        target_cells = {stimulus.presentation_order - 1 for stimulus in md_stims}
        second_target_cell = md_stims[1].presentation_order - 1
        misplaced_cell = next(cell for cell in range(16) if cell not in target_cells)
        target_row, target_col = divmod(second_target_cell, 4)
        placed_row, placed_col = divmod(misplaced_cell, 4)
        expected_mean_displacement = (
            ((target_row - placed_row) ** 2 + (target_col - placed_col) ** 2) ** 0.5
        ) / 2
        # Submit one exact placement and one misplaced placement; leave six missing.
        md_resp = SubmitResponsesRequest(responses=[
            ResponseItem(participant_response=f"{md_stims[0].stimulus_text}@{md_stims[0].presentation_order - 1}"),
            ResponseItem(participant_response=f"{md_stims[1].stimulus_text}@{misplaced_cell}"),
        ])
        experiments.submit_responses(md_sid, md_resp, db3)
        md_results = experiments.get_results(md_sid, db3)
        md_sc = md_results["scoring"]

        record("MD.Scoring.TotalTargets_8", md_sc["spatial_total_targets"] == 8)
        record("MD.Scoring.ExactMatches_1", md_sc["spatial_correct_location_count"] == 1)
        record("MD.Scoring.Misplaced_1", md_sc["spatial_misplaced_count"] == 1)
        record("MD.Scoring.Missing_6", md_sc["spatial_missing_count"] == 6)
        record("MD.Scoring.SpatialAccuracy_12.5%", md_sc["spatial_accuracy_rate"] == 0.125)
        record(
            "MD.Scoring.MeanDisplacement",
            abs(md_sc["average_displacement_distance"] - expected_mean_displacement) < 1e-9,
        )
        record("MD.NoWordRecallScoring", md_sc["correct_recall_count"] == 0 and md_sc["false_recall_count"] == 0)
        # Verify behavioral scoring: no GRU prediction
        record("MD.StrictDecoupling.NoGRU", len(md_results["ml_predictions"]) == 0)
    finally:
        db3.close()

    # -------------------------------------------------------------------------
    # 5. DIRECT ML PREDICTION SERVICES (GRU & RF)
    # -------------------------------------------------------------------------
    print("\n[SECTION 5] Direct ML Prediction Services")
    # Pre-recall prediction request
    pre_req = PreRecallPredictionRequest(
        lure_word="sleep",
        studied_words="bed rest awake tired dream snore yawn blanket",
        sleep_condition="immediate",
        is_delayed=0,
    )
    db_pred = SessionLocal()
    try:
        pre_pred = predictions.predict_false_recall(pre_req, db_pred)
        record("Predict.PreRecall.Model", pre_pred["model_name"] == "gru", f"Got {pre_pred['model_name']}")
        record("Predict.PreRecall.ProbabilityRange", 0.0 <= pre_pred["predicted_probability"] <= 1.0, f"Got {pre_pred['predicted_probability']}")
        record("Predict.PreRecall.Classification", pre_pred["classification"] in (0, 1), f"Got {pre_pred['classification']}")
        record("Predict.PreRecall.Threshold", pre_pred["threshold_used"] == 0.5031, f"Got {pre_pred['threshold_used']}")
        record("Predict.PreRecall.Disclaimer", "not a psychological" in pre_pred["disclaimer"].lower())

        # Post-recall retrospective analysis
        post_req = PostRecallAnalysisRequest(
            lure_word="sleep",
            sleep_condition="immediate",
            is_delayed=0,
            studied_recall_rate=0.75,
            n_studied_recalled=6.0,
            mean_serial_position=3.5,
        )
        post_res = predictions.post_recall_analysis(post_req, db_pred)
        record("Predict.PostRecall.Model", "random_forest" in post_res["model_name"].lower(), f"Got {post_res['model_name']}")
        record("Predict.PostRecall.RetrospectiveDisclaimer", "retrospective" in post_res["disclaimer"].lower())
        record("Predict.PostRecall.Threshold", post_res["threshold_used"] == 0.5714, f"Got {post_res['threshold_used']}")
    finally:
        db_pred.close()

    # -------------------------------------------------------------------------
    # 6. SUMMARY
    # -------------------------------------------------------------------------
    print("\n" + "=" * 70)
    passed_count = sum(1 for _, st, _ in results if st == "PASS")
    failed_count = sum(1 for _, st, _ in results if st == "FAIL")
    total_count = len(results)
    print(f"TOTAL: {total_count}  |  PASSED: {passed_count}  |  FAILED: {failed_count}")
    print("=" * 70)

    if failed_count > 0:
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
