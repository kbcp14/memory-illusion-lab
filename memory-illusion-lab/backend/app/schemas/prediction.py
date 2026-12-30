"""Pydantic schemas for model prediction endpoints."""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, Field, field_validator


DRM_LURES = [
    "anger", "chair", "city", "cold", "doctor", "mountain",
    "needle", "river", "rough", "sleep", "smell", "smoke",
    "soft", "sweet", "window",
]


class PreRecallPredictionRequest(BaseModel):
    """
    Input for GRU pre-recall false memory prediction.
    Uses ONLY features available before the recall test.
    Matches the exact feature schema from training.
    """
    lure_word: str = Field(
        ...,
        description="The critical DRM lure word (must be one of the 20 known lures)",
    )
    studied_words: str = Field(
        ...,
        description="Space-separated studied words for this list (up to 8 words)",
        min_length=2,
    )
    sleep_condition: str = Field(
        ...,
        description="Experimental condition: immediate | wake | sleep",
        pattern="^(immediate|wake|sleep)$",
    )
    is_delayed: int = Field(
        ...,
        description="1 = 12-hour delay between study and test, 0 = immediate",
        ge=0, le=1,
    )

    @field_validator("lure_word")
    @classmethod
    def lowercase(cls, v: str) -> str:
        return v.strip().lower()

    @field_validator("studied_words")
    @classmethod
    def lowercase_words(cls, v: str) -> str:
        return " ".join(w.strip().lower() for w in v.split() if w.strip())[:8]


class PreRecallPredictionResponse(BaseModel):
    model_name: str
    prediction_type: str
    lure_word: str
    studied_words: str
    sleep_condition: str
    predicted_probability: float
    classification: int
    threshold_used: float
    model_version: str
    disclaimer: str


class PostRecallAnalysisRequest(BaseModel):
    """
    Input for post-recall retrospective analysis.
    Requires recall-derived features — clearly NOT a prospective prediction.
    """
    lure_word: str
    sleep_condition: str = Field(..., pattern="^(immediate|wake|sleep)$")
    is_delayed: int = Field(..., ge=0, le=1)
    studied_recall_rate: float = Field(..., ge=0.0, le=1.0,
        description="Fraction of studied words the participant recalled (0–1)")
    n_studied_recalled: float = Field(..., ge=0.0,
        description="Count of studied words recalled")
    mean_serial_position: float = Field(..., ge=1.0,
        description="Mean serial position of recalled studied words")

    @field_validator("lure_word")
    @classmethod
    def lowercase(cls, v: str) -> str:
        return v.strip().lower()


class PostRecallAnalysisResponse(BaseModel):
    model_name: str
    prediction_type: str
    lure_word: str
    sleep_condition: str
    studied_recall_rate: float
    predicted_probability: float
    classification: int
    threshold_used: float
    model_version: str
    disclaimer: str
