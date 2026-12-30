"""
Experiment management endpoints.

POST /api/experiments/start
GET  /api/experiments/{session_id}
GET  /api/experiments/{session_id}/stimuli
POST /api/experiments/{session_id}/submit
GET  /api/experiments/{session_id}/results
"""
from __future__ import annotations
import logging
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.experiment import (
    StartSessionRequest,
    SessionResponse,
    StimulusOut,
    SubmitResponsesRequest,
    VisualMemorySubmitResponsesRequest,
    ResultOut,
)
from app.services import experiment_service as svc

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/experiments", tags=["experiments"])


@router.post("/start", response_model=SessionResponse, status_code=201)
def start_experiment(req: StartSessionRequest, db: Session = Depends(get_db)):
    """
    Start a new experiment session.
    Returns session_id which must be used in all subsequent calls.

    Experiment types:
    - `word_association` — DRM false memory paradigm
    - `visual_memory`   — Recognition memory with foils
    - `memory_delay`    — Retention interval comparison
    """
    try:
        session = svc.create_session(req, db)
        return session
    except Exception as e:
        logger.error("Failed to create session: %s", e)
        raise HTTPException(500, f"Could not create session: {e}")


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(session_id: str, db: Session = Depends(get_db)):
    """Retrieve experiment session metadata."""
    session = svc.get_session(session_id, db)
    if not session:
        raise HTTPException(404, f"Session not found: {session_id}")
    return session


@router.get("/{session_id}/stimuli", response_model=list[StimulusOut])
def get_stimuli(session_id: str, db: Session = Depends(get_db)):
    """
    Retrieve the presented stimuli for this session.
    Critical lures are excluded (was_presented=False).
    """
    session = svc.get_session(session_id, db)
    if not session:
        raise HTTPException(404, f"Session not found: {session_id}")
    return svc.get_session_stimuli(session_id, db)


@router.get("/{session_id}/recognition-distractors", response_model=list[StimulusOut])
def get_visual_recognition_distractors(session_id: str, db: Session = Depends(get_db)):
    """Return the stored foil set for a visual-memory recognition test."""
    session = svc.get_session(session_id, db)
    if not session:
        raise HTTPException(404, f"Session not found: {session_id}")
    if session.experiment_type != "visual_memory":
        raise HTTPException(400, "Recognition distractors are only available for visual-memory sessions.")
    return svc.get_session_visual_distractors(session_id, db)


@router.post("/{session_id}/submit", response_model=SessionResponse)
def submit_responses(
    session_id: str,
    req:        SubmitResponsesRequest,
    db:         Session = Depends(get_db),
):
    """
    Submit recall/recognition responses for a session.

    - Automatically scores responses.
    - Runs GRU prediction for word_association experiments.
    - Marks session as completed.
    - Rejects duplicate submissions.
    """
    try:
        session = svc.submit_responses(session_id, req, db)
        return session
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        logger.error("submit_responses error: %s", e)
        raise HTTPException(500, f"Submission failed: {e}")


@router.post("/{session_id}/submit-visual-recognition", response_model=SessionResponse)
def submit_visual_recognition(
    session_id: str,
    req: VisualMemorySubmitResponsesRequest,
    db: Session = Depends(get_db),
):
    """Submit visual recognition decisions, including a valid zero-selection trial."""
    session = svc.get_session(session_id, db)
    if not session:
        raise HTTPException(404, f"Session not found: {session_id}")
    if session.experiment_type != "visual_memory":
        raise HTTPException(400, "Recognition decisions are only valid for visual-memory sessions.")
    try:
        return svc.submit_responses(session_id, req, db)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        logger.error("visual_recognition submission error: %s", e)
        raise HTTPException(500, f"Submission failed: {e}")


@router.get("/{session_id}/results")
def get_results(session_id: str, db: Session = Depends(get_db)):
    """
    Retrieve scored results and ML predictions for a completed session.
    """
    session = svc.get_session(session_id, db)
    if not session:
        raise HTTPException(404, f"Session not found: {session_id}")
    if session.status != "completed":
        raise HTTPException(400, "Session not yet completed.")

    result      = svc.get_results(session_id, db)
    predictions = svc.get_predictions(session_id, db)
    scoring = {
        "correct_recall_count":      result.correct_recall_count      if result else 0,
        "false_recall_count":        result.false_recall_count        if result else 0,
        "intrusion_count":           result.intrusion_count           if result else 0,
        "omission_count":            result.omission_count            if result else 0,
        "studied_recall_rate":       result.studied_recall_rate       if result else 0.0,
        "false_recall_rate":         result.false_recall_rate         if result else 0.0,
        "correct_recognition_rate":  result.correct_recognition_rate  if result else 0.0,
        "false_recognition_rate":    result.false_recognition_rate    if result else 0.0,
    } if result else None

    if session.experiment_type == "memory_delay":
        spatial = svc.get_spatial_score(session_id, db)
        scoring = {
            **(scoring or {}),
            "spatial_total_targets": spatial.total_targets,
            "spatial_correct_location_count": spatial.correct_location_count,
            "spatial_misplaced_count": spatial.misplaced_count,
            "spatial_missing_count": spatial.missing_count,
            "spatial_accuracy_rate": spatial.spatial_accuracy_rate,
            "average_displacement_distance": spatial.average_displacement_distance,
        }
    elif session.experiment_type == "word_association":
        # Return the stored lure only after completion. The presented-stimuli
        # endpoint intentionally omits it during study.
        scoring = {
            **(scoring or {}),
            "critical_lure_word": svc.get_critical_lure_word(session_id, db),
        }

    return {
        "session_id":     session_id,
        "experiment_type": session.experiment_type,
        "status":         session.status,
        "scoring": scoring,
        "ml_predictions": [
            {
                "model_name":            p.model_name,
                "prediction_type":       p.prediction_type,
                "lure_word":             p.lure_word,
                "predicted_probability": p.predicted_probability,
                "classification":        p.classification,
                "threshold_used":        p.threshold_used,
                "model_version":         p.model_version,
                "disclaimer":            (
                    "Experimental ML estimate. Not a psychological assessment."
                ),
            }
            for p in predictions
        ],
    }
