"""
Model information endpoints.

GET /api/model/metrics
GET /api/model/comparison
GET /api/model/feature-importance
"""
from fastapi import APIRouter, HTTPException
from app.services import analytics_service as svc

router = APIRouter(prefix="/api/model", tags=["models"])


@router.get("/metrics")
def model_metrics():
    """
    Actual test-set metrics for all trained models.
    Loaded from ml/artifacts/model_metrics.json — not hardcoded.
    """
    try:
        return svc.get_model_metrics()
    except Exception as e:
        raise HTTPException(500, str(e))


@router.get("/comparison")
def model_comparison():
    """
    Comparison of Random Forest, Feedforward NN, and GRU models.
    Covers both pre-recall and post-recall settings.
    Explains why GRU is best for pre-recall, RF best for post-recall.
    """
    try:
        return svc.get_model_comparison()
    except Exception as e:
        raise HTTPException(500, str(e))


@router.get("/feature-importance")
def feature_importance():
    """
    Random Forest feature importances for pre-recall and post-recall models.
    Shows which features are most predictive of false memory formation.
    """
    try:
        return svc.get_feature_importance()
    except Exception as e:
        raise HTTPException(500, str(e))
