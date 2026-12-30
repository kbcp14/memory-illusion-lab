"""experiment_responses table."""
from datetime import datetime
from sqlalchemy import String, Integer, Float, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class ExperimentResponse(Base):
    __tablename__ = "experiment_responses"

    id: Mapped[int]                 = mapped_column(primary_key=True, index=True)
    session_id: Mapped[str]         = mapped_column(
        String(36), ForeignKey("experiment_sessions.session_id", ondelete="CASCADE"), index=True
    )
    stimulus_id: Mapped[int|None]   = mapped_column(
        Integer, ForeignKey("experiment_stimuli.id", ondelete="SET NULL"), nullable=True
    )
    participant_response: Mapped[str]  = mapped_column(String(512))
    # correct_recall | false_recall | intrusion | correct_rejection | false_recognition | miss
    response_type: Mapped[str|None]    = mapped_column(String(32), nullable=True)
    response_time_ms: Mapped[float|None] = mapped_column(Float, nullable=True)
    submitted_at: Mapped[datetime]     = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    session:  Mapped["ExperimentSession"]   = relationship("ExperimentSession",  back_populates="responses")
    stimulus: Mapped["ExperimentStimulus|None"] = relationship("ExperimentStimulus", back_populates="responses")
