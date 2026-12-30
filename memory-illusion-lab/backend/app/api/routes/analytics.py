"""
Analytics endpoints — all data loaded from real ml/artifacts/ files.
No hardcoded statistics.

GET /api/dataset/summary
GET /api/analytics/false-recall-by-condition
GET /api/analytics/top-critical-lures
GET /api/analytics/retention-comparison
GET /api/analytics/memory-distortion
"""
from fastapi import APIRouter, HTTPException, Query
from app.services import analytics_service as svc

router = APIRouter(tags=["analytics"])


@router.get("/api/dataset/summary")
def dataset_summary():
    """
    Summary statistics from the real OSF DRM dataset
    (488 participants, 20 DRM word lists, 9,760 observations).
    """
    try:
        return svc.get_dataset_summary()
    except Exception as e:
        raise HTTPException(500, f"Could not load dataset stats: {e}")


@router.get("/api/analytics/false-recall-by-condition")
def false_recall_by_condition():
    """False recall rates broken down by experimental condition (immediate / wake / sleep)."""
    try:
        return svc.get_false_recall_by_condition()
    except Exception as e:
        raise HTTPException(500, str(e))


@router.get("/api/analytics/top-critical-lures")
def top_critical_lures(top_n: int = Query(15, ge=1, le=20)):
    """Top critical lure words ranked by false recall rate."""
    try:
        return svc.get_top_critical_lures(top_n)
    except Exception as e:
        raise HTTPException(500, str(e))


@router.get("/api/analytics/retention-comparison")
def retention_comparison():
    """Compare false recall rates between immediate and 12-hour delayed conditions."""
    try:
        return svc.get_retention_comparison()
    except Exception as e:
        raise HTTPException(500, str(e))


@router.get("/api/analytics/memory-distortion")
def memory_distortion():
    """
    Memory distortion summary: serial position effects,
    class balance, top lures, and theoretical context.
    """
    try:
        return svc.get_memory_distortion_summary()
    except Exception as e:
        raise HTTPException(500, str(e))
