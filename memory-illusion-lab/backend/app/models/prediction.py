"""model_predictions table."""
from datetime import datetime
from sqlalchemy import String, Float, Boolean, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class ModelPrediction(Base):
    __tablename__ = "model_predictions"

    id: Mapped[int]                      = mapped_column(primary_key=True, index=True)
    session_id: Mapped[str]              = mapped_column(
        String(36), ForeignKey("experiment_sessions.session_id", ondelete="CASCADE"), index=True
    )
    model_name: Mapped[str]              = mapped_column(String(64))   # gru | random_forest | feedforward_nn
    prediction_type: Mapped[str]         = mapped_column(String(32))   # pre_recall | post_recall
    lure_word: Mapped[str]               = mapped_column(String(128))
    studied_words: Mapped[str]           = mapped_column(String(512))  # space-separated
    sleep_condition: Mapped[str]         = mapped_column(String(16))   # immediate | wake | sleep
    predicted_probability: Mapped[float] = mapped_column(Float)
    classification: Mapped[int]          = mapped_column()             # 0 or 1
    threshold_used: Mapped[float]        = mapped_column(Float)
    model_version: Mapped[str]           = mapped_column(String(32), default="2.0")
    is_experimental: Mapped[bool]        = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime]         = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    session: Mapped["ExperimentSession"] = relationship("ExperimentSession", back_populates="predictions")
