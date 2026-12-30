"""Pydantic request and response schemas for experiments."""
from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator


# ── Session ───────────────────────────────────────────────────────────────────

class StartSessionRequest(BaseModel):
    experiment_type: str = Field(
        ...,
        description="word_association | visual_memory | memory_delay",
        pattern="^(word_association|visual_memory|memory_delay)$",
    )
    study_condition: Optional[str] = Field(
        None, description="immediate | wake | sleep",
        pattern="^(immediate|wake|sleep)$",
    )
    retention_interval: Optional[str] = Field(
        None, description="immediate | 12h",
        pattern="^(immediate|12h)$",
    )


class SessionResponse(BaseModel):
    session_id: str
    experiment_type: str
    study_condition: Optional[str]
    retention_interval: Optional[str]
    status: str
    started_at: datetime

    model_config = {"from_attributes": True}


# ── Stimuli ───────────────────────────────────────────────────────────────────

class StimulusOut(BaseModel):
    id: int
    stimulus_text: str
    stimulus_type: str
    presentation_order: int
    is_critical_lure: bool
    was_presented: bool

    model_config = {"from_attributes": True}


# ── Responses ─────────────────────────────────────────────────────────────────

class ResponseItem(BaseModel):
    participant_response: str = Field(..., min_length=1, max_length=256)
    response_time_ms: Optional[float] = Field(None, ge=0, le=120_000)

    @field_validator("participant_response")
    @classmethod
    def strip_and_lower(cls, v: str) -> str:
        return v.strip().lower()


class SubmitResponsesRequest(BaseModel):
    responses: list[ResponseItem] = Field(..., min_length=1, max_length=200)


class VisualMemorySubmitResponsesRequest(BaseModel):
    """Visual-memory submissions may be empty when no images are endorsed."""
    responses: list[ResponseItem] = Field(..., max_length=200)


# ── Results ───────────────────────────────────────────────────────────────────

class ResultOut(BaseModel):
    session_id: str
    experiment_type: str
    correct_recall_count: int
    false_recall_count: int
    intrusion_count: int
    omission_count: int
    studied_recall_rate: float
    false_recall_rate: float
    correct_recognition_count: int
    false_recognition_count: int
    correct_recognition_rate: float
    false_recognition_rate: float
    completed_at: datetime

    model_config = {"from_attributes": True}
