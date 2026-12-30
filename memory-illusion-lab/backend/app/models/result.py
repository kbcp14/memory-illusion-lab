"""experiment_results table."""
from datetime import datetime
from sqlalchemy import String, Integer, Float, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class ExperimentResult(Base):
    __tablename__ = "experiment_results"

    id: Mapped[int]                      = mapped_column(primary_key=True, index=True)
    session_id: Mapped[str]              = mapped_column(
        String(36), ForeignKey("experiment_sessions.session_id", ondelete="CASCADE"),
        unique=True, index=True,
    )
    # Word association / DRM
    correct_recall_count: Mapped[int]    = mapped_column(Integer, default=0)
    false_recall_count: Mapped[int]      = mapped_column(Integer, default=0)
    intrusion_count: Mapped[int]         = mapped_column(Integer, default=0)
    omission_count: Mapped[int]          = mapped_column(Integer, default=0)
    studied_recall_rate: Mapped[float]   = mapped_column(Float, default=0.0)
    false_recall_rate: Mapped[float]     = mapped_column(Float, default=0.0)
    # Visual / recognition
    correct_recognition_count: Mapped[int]  = mapped_column(Integer, default=0)
    false_recognition_count: Mapped[int]    = mapped_column(Integer, default=0)
    correct_recognition_rate: Mapped[float] = mapped_column(Float, default=0.0)
    false_recognition_rate: Mapped[float]   = mapped_column(Float, default=0.0)
    # Timing
    completed_at: Mapped[datetime]       = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    session: Mapped["ExperimentSession"] = relationship("ExperimentSession", back_populates="result")
