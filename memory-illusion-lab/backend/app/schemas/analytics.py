"""Pydantic schemas for analytics and model metric endpoints."""
from __future__ import annotations
from typing import Any
from pydantic import BaseModel


class DatasetSummaryResponse(BaseModel):
    n_participants: int
    n_drm_lists: int
    n_total_rows: int
    false_recall_rate: float
    false_recall_rate_immediate: float
    false_recall_rate_delayed: float
    class_imbalance_ratio: float
    vocab_size: int
    source: str
    doi: str


class ConditionStatsResponse(BaseModel):
    condition: str
    false_recall_rate: float
    n_observations: int


class LureStatsResponse(BaseModel):
    lure_word: str
    false_recall_rate: float


class ModelMetricsResponse(BaseModel):
    model_name: str
    setting: str   # pre_recall | post_recall
    roc_auc: float
    pr_auc: float
    f1: float
    accuracy: float
    precision: float
    recall: float
    threshold: float


class ModelComparisonResponse(BaseModel):
    models: list[ModelMetricsResponse]
    best_pre_recall_model: str
    best_pre_recall_roc_auc: float
    note: str
