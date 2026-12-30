"""
Memory Illusion Lab — Experiment Service
Handles CRUD for experiment sessions, stimuli, responses, and results.
"""
from __future__ import annotations
import logging
import random
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.experiment import ExperimentSession
from app.models.stimulus   import ExperimentStimulus
from app.models.response   import ExperimentResponse
from app.models.result     import ExperimentResult
from app.models.prediction import ModelPrediction
from app.schemas.experiment import StartSessionRequest, SubmitResponsesRequest
from app.services import scoring_service as scorer
from app.services.model_service import (
    get_studied_words_for_lure,
    get_lure_word_encoding,
    predict_pre_recall_gru,
    _load_drm_wordlists,
)

logger = logging.getLogger(__name__)

# Visual memory object lists
_VISUAL_PRESENTED  = ["apple","bicycle","bridge","camera","candle","door","fish",
                       "guitar","hammer","house","lamp","map","moon","pen","phone",
                       "piano","ship","star","table","tree"]
_VISUAL_DISTRACTORS= ["balloon","boot","bucket","clock","cloud","coin","comb",
                       "crown","cup","egg","fan","flag","glass","globe","key",
                       "knife","ladder","leaf","lens","mirror"]


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ── Session creation ───────────────────────────────────────────────────────────

def create_session(req: StartSessionRequest, db: Session) -> ExperimentSession:
    session = ExperimentSession(
        session_id         = str(uuid.uuid4()),
        experiment_type    = req.experiment_type,
        study_condition    = req.study_condition or "immediate",
        retention_interval = req.retention_interval or "immediate",
        status             = "started",
    )
    db.add(session)
    db.flush()   # get session.id before creating stimuli

    _create_stimuli(session, db)
    db.commit()
    db.refresh(session)
    logger.info("Created session %s (%s)", session.session_id, req.experiment_type)
    return session


def _create_stimuli(session: ExperimentSession, db: Session) -> None:
    """Generate stimulus set appropriate for the experiment type."""
    etype = session.experiment_type

    if etype == "word_association":
        _create_drm_stimuli(session, db)
    elif etype == "visual_memory":
        _create_visual_stimuli(session, db)
    elif etype == "memory_delay":
        _create_delay_stimuli(session, db)


def _create_drm_stimuli(session: ExperimentSession, db: Session) -> None:
    """Pick a random DRM list; add studied words + mark lure (NOT presented)."""
    wordlists  = _load_drm_wordlists()
    lure_word  = random.choice(list(wordlists.keys()))
    words      = wordlists[lure_word]

    # Shuffle presentation order
    ordered_words = words[:]
    random.shuffle(ordered_words)

    for i, word in enumerate(ordered_words):
        db.add(ExperimentStimulus(
            session_id         = session.session_id,
            stimulus_text      = word,
            stimulus_type      = "studied_word",
            presentation_order = i + 1,
            is_critical_lure   = False,
            was_presented      = True,
        ))

    # Critical lure — recorded in DB but NOT shown to participant
    db.add(ExperimentStimulus(
        session_id         = session.session_id,
        stimulus_text      = lure_word,
        stimulus_type      = "critical_lure",
        presentation_order = 999,
        is_critical_lure   = True,
        was_presented      = False,
    ))


def _create_visual_stimuli(session: ExperimentSession, db: Session) -> None:
    presented  = random.sample(_VISUAL_PRESENTED, 15)
    distractors= random.sample(_VISUAL_DISTRACTORS, 10)

    for i, item in enumerate(presented):
        db.add(ExperimentStimulus(
            session_id=session.session_id, stimulus_text=item,
            stimulus_type="image", presentation_order=i+1,
            is_critical_lure=False, was_presented=True,
        ))
    for j, item in enumerate(distractors):
        db.add(ExperimentStimulus(
            session_id=session.session_id, stimulus_text=item,
            stimulus_type="distractor", presentation_order=100+j,
            is_critical_lure=False, was_presented=False,
        ))


def _create_delay_stimuli(session: ExperimentSession, db: Session) -> None:
    """Create the object and cell targets for the spatial reconstruction task."""
    object_ids = ["apple", "key", "clock", "book", "bell", "star", "cup", "lamp"]
    cells = random.sample(range(16), len(object_ids))
    for obj_id, cell in zip(object_ids, cells):
        db.add(ExperimentStimulus(
            session_id=session.session_id, stimulus_text=obj_id,
            stimulus_type="spatial_object", presentation_order=cell + 1,
            is_critical_lure=False, was_presented=True,
        ))


# ── Session retrieval ──────────────────────────────────────────────────────────

def get_session(session_id: str, db: Session) -> ExperimentSession | None:
    return db.query(ExperimentSession).filter(
        ExperimentSession.session_id == session_id
    ).first()


def get_session_stimuli(session_id: str, db: Session) -> list[ExperimentStimulus]:
    return (
        db.query(ExperimentStimulus)
        .filter(
            ExperimentStimulus.session_id == session_id,
            ExperimentStimulus.was_presented == True,
        )
        .order_by(ExperimentStimulus.presentation_order)
        .all()
    )


def get_session_visual_distractors(session_id: str, db: Session) -> list[ExperimentStimulus]:
    """Return the exact foil set stored for a visual recognition session."""
    return (
        db.query(ExperimentStimulus)
        .filter(
            ExperimentStimulus.session_id == session_id,
            ExperimentStimulus.stimulus_type == "distractor",
            ExperimentStimulus.is_critical_lure == False,
        )
        .order_by(ExperimentStimulus.presentation_order)
        .all()
    )


# ── Response submission ────────────────────────────────────────────────────────

def submit_responses(
    session_id: str,
    req:        SubmitResponsesRequest,
    db:         Session,
) -> ExperimentSession:
    session = get_session(session_id, db)
    if session is None:
        raise ValueError(f"Session not found: {session_id}")
    if session.status == "completed":
        raise ValueError("Session already completed — duplicate submission rejected.")

    # Persist responses
    for item in req.responses:
        db.add(ExperimentResponse(
            session_id           = session_id,
            participant_response = item.participant_response,
            response_time_ms     = item.response_time_ms,
        ))

    # Score and store result
    result = _score_session(session, req.responses, db)
    db.add(result)

    # For word association, run GRU prediction
    if session.experiment_type == "word_association":
        _run_gru_prediction(session, db)

    session.status       = "completed"
    session.completed_at = _utcnow()
    db.commit()
    db.refresh(session)
    return session


def _score_session(
    session:   ExperimentSession,
    responses: list,
    db:        Session,
) -> ExperimentResult:
    """Dispatch to the correct scorer based on experiment type."""
    response_texts = [r.participant_response for r in responses]
    result         = ExperimentResult(session_id=session.session_id)

    all_stimuli = (
        db.query(ExperimentStimulus)
        .filter(ExperimentStimulus.session_id == session.session_id)
        .all()
    )

    if session.experiment_type == "word_association":
        studied = [s.stimulus_text for s in all_stimuli if s.stimulus_type == "studied_word"]
        lures   = [s.stimulus_text for s in all_stimuli if s.is_critical_lure]
        lure    = lures[0] if lures else ""

        sc = scorer.score_word_association(response_texts, studied, lure)
        result.correct_recall_count  = sc.correct_recall_count
        result.false_recall_count    = sc.false_recall_count
        result.intrusion_count       = sc.intrusion_count
        result.omission_count        = sc.omission_count
        result.studied_recall_rate   = sc.studied_recall_rate
        result.false_recall_rate     = sc.false_recall_rate

    elif session.experiment_type == "visual_memory":
        presented   = [s.stimulus_text for s in all_stimuli if s.was_presented]
        distractors = [s.stimulus_text for s in all_stimuli if not s.was_presented and not s.is_critical_lure]

        sc = scorer.score_visual_memory(response_texts, presented, distractors)
        result.correct_recognition_count = sc.correct_recognition_count
        result.false_recognition_count   = sc.false_recognition_count
        result.correct_recognition_rate  = sc.correct_recognition_rate
        result.false_recognition_rate    = sc.false_recognition_rate

    elif session.experiment_type == "memory_delay":
        targets = {
            s.stimulus_text.strip().lower(): s.presentation_order - 1
            for s in all_stimuli if s.stimulus_type == "spatial_object" and s.was_presented
        }
        placed = _spatial_positions(response_texts, targets)
        # The legacy result table has no spatial columns. Preserve its schema and
        # compute the authoritative spatial metrics from persisted rows on GET.
        scorer.score_spatial_memory(placed, targets)

    return result


def _run_gru_prediction(session: ExperimentSession, db: Session) -> None:
    """Run GRU pre-recall prediction for word_association experiments."""
    try:
        stimuli  = db.query(ExperimentStimulus).filter(
            ExperimentStimulus.session_id == session.session_id
        ).all()
        studied  = [s.stimulus_text for s in stimuli if s.stimulus_type == "studied_word"]
        lures    = [s.stimulus_text for s in stimuli if s.is_critical_lure]
        if not lures:
            return
        lure_word     = lures[0]
        studied_words = " ".join(studied)

        pred = predict_pre_recall_gru(
            studied_words   = studied_words,
            sleep_condition = session.study_condition or "immediate",
            is_delayed      = 1 if session.retention_interval == "12h" else 0,
        )
        db.add(ModelPrediction(
            session_id            = session.session_id,
            model_name            = pred["model_name"],
            prediction_type       = pred["prediction_type"],
            lure_word             = lure_word,
            studied_words         = studied_words,
            sleep_condition       = session.study_condition or "immediate",
            predicted_probability = pred["predicted_probability"],
            classification        = pred["classification"],
            threshold_used        = pred["threshold_used"],
            model_version         = pred["model_version"],
            is_experimental       = True,
        ))
    except Exception as exc:
        logger.error("GRU prediction failed for session %s: %s", session.session_id, exc)


# ── Results retrieval ──────────────────────────────────────────────────────────

def get_results(session_id: str, db: Session) -> ExperimentResult | None:
    return db.query(ExperimentResult).filter(
        ExperimentResult.session_id == session_id
    ).first()


def get_spatial_score(session_id: str, db: Session) -> scorer.SpatialMemoryScore:
    stimuli = get_session_stimuli(session_id, db)
    targets = {
        s.stimulus_text.strip().lower(): s.presentation_order - 1
        for s in stimuli if s.stimulus_type == "spatial_object"
    }
    responses = db.query(ExperimentResponse).filter(
        ExperimentResponse.session_id == session_id
    ).all()
    placed = _spatial_positions([r.participant_response for r in responses], targets)
    return scorer.score_spatial_memory(placed, targets)


def get_critical_lure_word(session_id: str, db: Session) -> str | None:
    lure = db.query(ExperimentStimulus).filter(
        ExperimentStimulus.session_id == session_id,
        ExperimentStimulus.is_critical_lure == True,
    ).first()
    return lure.stimulus_text if lure else None


def _spatial_positions(responses: list[str], targets: dict[str, int]) -> dict[str, int]:
    placed: dict[str, int] = {}
    for response in responses:
        parts = response.strip().lower().split("@", 1)
        if len(parts) != 2 or parts[0] not in targets:
            continue
        try:
            cell = int(parts[1])
        except ValueError:
            continue
        if 0 <= cell < 16:
            placed[parts[0]] = cell
    return placed


def get_predictions(session_id: str, db: Session) -> list[ModelPrediction]:
    return db.query(ModelPrediction).filter(
        ModelPrediction.session_id == session_id
    ).all()
