"""experiment_sessions table."""
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Enum as SAEnum, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base
import enum


class ExperimentType(str, enum.Enum):
    WORD_ASSOCIATION = "word_association"   # DRM false memory
    VISUAL_MEMORY    = "visual_memory"      # recognition / visual confusion
    MEMORY_DELAY     = "memory_delay"       # retention-interval comparison


class SessionStatus(str, enum.Enum):
    STARTED   = "started"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class ExperimentSession(Base):
    __tablename__ = "experiment_sessions"

    id: Mapped[int]          = mapped_column(primary_key=True, index=True)
    session_id: Mapped[str]  = mapped_column(
        String(36), unique=True, index=True,
        default=lambda: str(uuid.uuid4()),
    )
    experiment_type: Mapped[str]      = mapped_column(String(32))
    study_condition: Mapped[str|None] = mapped_column(String(32), nullable=True)
    retention_interval: Mapped[str|None] = mapped_column(String(16), nullable=True)
    started_at: Mapped[datetime]      = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    completed_at: Mapped[datetime|None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    status: Mapped[str] = mapped_column(String(16), default="started")

    stimuli:     Mapped[list["ExperimentStimulus"]]  = relationship(
        "ExperimentStimulus",  back_populates="session", cascade="all, delete-orphan"
    )
    responses:   Mapped[list["ExperimentResponse"]]  = relationship(
        "ExperimentResponse", back_populates="session", cascade="all, delete-orphan"
    )
    result:      Mapped["ExperimentResult|None"]      = relationship(
        "ExperimentResult",  back_populates="session", cascade="all, delete-orphan", uselist=False
    )
    predictions: Mapped[list["ModelPrediction"]]     = relationship(
        "ModelPrediction",   back_populates="session", cascade="all, delete-orphan"
    )
