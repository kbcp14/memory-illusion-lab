"""
Prediction endpoints.

POST /api/predict/false-recall        — GRU pre-recall (prospective)
POST /api/predict/post-recall-analysis — RF post-recall (retrospective)
GET  /api/predict/drm-lists           — Available DRM lists with lures
"""
from __future__ import annotations
import logging
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.prediction import (
    PreRecallPredictionRequest,
    PreRecallPredictionResponse,
    PostRecallAnalysisRequest,
    PostRecallAnalysisResponse,
)
from app.services.model_service import (
    predict_pre_recall_gru,
    predict_post_recall_rf,
    get_lure_word_encoding,
    _load_drm_wordlists,
    _condition_to_code,
)
from app.models.prediction import ModelPrediction

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/predict", tags=["predictions"])


@router.post("/false-recall", response_model=PreRecallPredictionResponse)
def predict_false_recall(req: PreRecallPredictionRequest, db: Session = Depends(get_db)):
    """
    **GRU Pre-Recall Prediction** (primary deep learning model).

    Uses ONLY features available BEFORE the memory test:
    - Studied word sequence
    - Experimental condition (immediate / wake / sleep)
    - Retention interval

    Does NOT use recall-derived features.
    Result is an experimental research estimate — not a diagnosis.
    """
    try:
        result = predict_pre_recall_gru(
            studied_words   = req.studied_words,
            sleep_condition = req.sleep_condition,
            is_delayed      = req.is_delayed,
        )
        result["lure_word"]     = req.lure_word
        result["studied_words"] = req.studied_words

        # Persist prediction (session-independent standalone call) if real DB session
        if hasattr(db, "add"):
            try:
                db.add(ModelPrediction(
                    session_id            = "standalone",
                    model_name            = result["model_name"],
                    prediction_type       = result["prediction_type"],
                    lure_word             = req.lure_word,
                    studied_words         = req.studied_words,
                    sleep_condition       = req.sleep_condition,
                    predicted_probability = result["predicted_probability"],
                    classification        = result["classification"],
                    threshold_used        = result["threshold_used"],
                    model_version         = result["model_version"],
                ))
                db.commit()
            except Exception as dbe:
                logger.warning("Could not persist standalone prediction: %s", dbe)
        return result
    except FileNotFoundError as e:
        raise HTTPException(503, f"Model not loaded: {e}")
    except Exception as e:
        logger.error("GRU inference error: %s", e)
        raise HTTPException(500, f"Inference error: {e}")


@router.post("/post-recall-analysis", response_model=PostRecallAnalysisResponse)
def post_recall_analysis(req: PostRecallAnalysisRequest, db: Session = Depends(get_db)):
    """
    **Post-Recall Retrospective Analysis** (Random Forest).

    ⚠ Uses recall-derived features that are only available AFTER the memory test.
    This is NOT a prospective prediction — it is a post-hoc analysis tool.
    """
    try:
        enc  = get_lure_word_encoding(req.lure_word)
        code = _condition_to_code(req.sleep_condition)

        result = predict_post_recall_rf(
            lure_word_enc        = enc,
            sleep_condition_code = code,
            is_delayed           = req.is_delayed,
            studied_recall_rate  = req.studied_recall_rate,
            n_studied_recalled   = req.n_studied_recalled,
            mean_serial_position = req.mean_serial_position,
        )
        result["lure_word"]          = req.lure_word
        result["studied_recall_rate"]= req.studied_recall_rate
        return result
    except FileNotFoundError as e:
        raise HTTPException(503, f"Model not loaded: {e}")
    except Exception as e:
        logger.error("Post-recall RF error: %s", e)
        raise HTTPException(500, f"Analysis error: {e}")


@router.get("/drm-lists")
def get_drm_lists():
    """Return all 20 DRM lists with their lure words and studied words."""
    try:
        wordlists = _load_drm_wordlists()
        return {
            "total_lists": len(wordlists),
            "lists": [
                {
                    "lure_word":     lure,
                    "studied_words": words,
                    "list_length":   len(words),
                }
                for lure, words in wordlists.items()
            ],
        }
    except Exception as e:
        raise HTTPException(500, str(e))
