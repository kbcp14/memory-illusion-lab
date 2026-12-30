"""experiment_stimuli table."""
from sqlalchemy import String, Boolean, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class ExperimentStimulus(Base):
    __tablename__ = "experiment_stimuli"

    id: Mapped[int]            = mapped_column(primary_key=True, index=True)
    session_id: Mapped[str]    = mapped_column(
        String(36), ForeignKey("experiment_sessions.session_id", ondelete="CASCADE"), index=True
    )
    stimulus_text: Mapped[str] = mapped_column(String(256))
    stimulus_type: Mapped[str] = mapped_column(String(32))  # studied_word | critical_lure | distractor | image
    presentation_order: Mapped[int]   = mapped_column(Integer)
    is_critical_lure: Mapped[bool]    = mapped_column(Boolean, default=False)
    was_presented: Mapped[bool]       = mapped_column(Boolean, default=True)

    session:   Mapped["ExperimentSession"]           = relationship("ExperimentSession", back_populates="stimuli")
    responses: Mapped[list["ExperimentResponse"]]    = relationship(
        "ExperimentResponse", back_populates="stimulus", cascade="all, delete-orphan"
    )
