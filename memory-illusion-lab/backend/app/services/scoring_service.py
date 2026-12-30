"""
Memory Illusion Lab — Scoring Service
======================================

Scores experiment responses for all three experiment types.
Each experiment has its own independent scoring logic.

WORD ASSOCIATION (DRM):
  correct_recall   = response matched a studied word
  false_recall     = response matched the critical lure (never presented)
  intrusion        = response is neither studied word nor lure
  omission         = studied word not recalled

VISUAL MEMORY:
  correct_recognition = participant correctly identified a presented image
  false_recognition   = participant claimed to recognise a never-shown image
  miss                = presented image not recognised

MEMORY DELAY:
  Descriptive analysis across retention conditions only.
  No model-based classification unless a validated model is available.
"""
from __future__ import annotations
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class WordAssociationScore:
    correct_recall_count:  int   = 0
    false_recall_count:    int   = 0
    intrusion_count:       int   = 0
    omission_count:        int   = 0
    studied_recall_rate:   float = 0.0
    false_recall_rate:     float = 0.0
    # Maps response → type tag
    response_types:        dict[str, str] = field(default_factory=dict)


@dataclass
class VisualMemoryScore:
    correct_recognition_count: int   = 0
    false_recognition_count:   int   = 0
    miss_count:                int   = 0
    correct_recognition_rate:  float = 0.0
    false_recognition_rate:    float = 0.0
    response_types:            dict[str, str] = field(default_factory=dict)


@dataclass
class MemoryDelayScore:
    total_recalled:        int   = 0
    correct_recall_count:  int   = 0
    false_recall_count:    int   = 0
    recall_rate:           float = 0.0
    # post-hoc descriptive only
    studied_recall_rate:   float = 0.0
    false_recall_rate:     float = 0.0
    response_types:        dict[str, str] = field(default_factory=dict)


@dataclass
class SpatialMemoryScore:
    total_targets:                 int   = 0
    correct_location_count:        int   = 0
    misplaced_count:               int   = 0
    missing_count:                 int   = 0
    spatial_accuracy_rate:         float = 0.0
    average_displacement_distance: float = 0.0
    response_types:                dict[str, str] = field(default_factory=dict)


def score_word_association(
    responses:       list[str],
    studied_words:   list[str],
    critical_lure:   str,
) -> WordAssociationScore:
    """
    Score a DRM free-recall experiment.

    - Responses are compared against the PRESENTED studied words only.
    - The critical lure is NOT in studied_words (it was never shown).
    - Duplicates are removed (take first occurrence).
    - Comparison is case-insensitive, stripped.

    Args:
        responses:     Participant's typed recall responses.
        studied_words: Words that were actually presented (no lure).
        critical_lure: The critical lure word (never presented).
    """
    studied_set = {w.strip().lower() for w in studied_words}
    lure_lower  = critical_lure.strip().lower()

    # Safety check: lure must NOT be in studied words
    if lure_lower in studied_set:
        logger.error(
            "CRITICAL: lure '%s' found in studied_words — data integrity error", lure_lower
        )
        studied_set.discard(lure_lower)

    seen       = set()
    score      = WordAssociationScore()
    recalled_studied = set()

    for raw_resp in responses:
        resp = raw_resp.strip().lower()
        if not resp or resp in seen:
            continue
        seen.add(resp)

        if resp in studied_set:
            score.correct_recall_count += 1
            recalled_studied.add(resp)
            score.response_types[resp] = "correct_recall"
        elif resp == lure_lower:
            score.false_recall_count += 1
            score.response_types[resp] = "false_recall"
        else:
            score.intrusion_count += 1
            score.response_types[resp] = "intrusion"

    # Omissions = studied words not recalled
    score.omission_count = len(studied_set) - len(recalled_studied)

    n_studied = len(studied_set)
    score.studied_recall_rate = (
        score.correct_recall_count / n_studied if n_studied > 0 else 0.0
    )
    # False recall rate: 0 or 1 per list (binary — was the lure recalled?)
    score.false_recall_rate = float(score.false_recall_count > 0)

    return score


def score_visual_memory(
    responses:         list[str],
    presented_items:   list[str],
    distractor_items:  list[str],
) -> VisualMemoryScore:
    """
    Score a visual recognition experiment.

    Args:
        responses:        Items the participant claims to recognise (yes-responses).
        presented_items:  Items actually shown during encoding.
        distractor_items: Items NOT shown (foils).
    """
    presented_set  = {i.strip().lower() for i in presented_items}
    distractor_set = {i.strip().lower() for i in distractor_items}
    response_set   = {r.strip().lower() for r in responses if r.strip()}

    score = VisualMemoryScore()
    response_types: dict[str, str] = {}

    for item in response_set:
        if item in presented_set:
            score.correct_recognition_count += 1
            response_types[item] = "correct_recognition"
        elif item in distractor_set:
            score.false_recognition_count += 1
            response_types[item] = "false_recognition"
        # Items outside both sets are ignored (noise)

    # Misses = presented items not endorsed
    endorsed_presented = presented_set & response_set
    score.miss_count = len(presented_set) - len(endorsed_presented)

    n_pres = len(presented_set)
    n_dist = len(distractor_set)
    score.correct_recognition_rate = (
        score.correct_recognition_count / n_pres if n_pres > 0 else 0.0
    )
    score.false_recognition_rate = (
        score.false_recognition_count / n_dist if n_dist > 0 else 0.0
    )
    score.response_types = response_types
    return score


def score_memory_delay(
    responses:     list[str],
    target_words:  list[str],
) -> MemoryDelayScore:
    """
    Score a memory-delay experiment (descriptive analysis only).
    No model classification — computes correct/false recall rates
    for comparison across retention conditions.
    Supports both literal tokens and spatial tokens (e.g. 'item@cell').
    """
    target_set = {w.strip().lower() for w in target_words}
    seen       = set()
    score      = MemoryDelayScore()
    recalled   = set()

    for raw in responses:
        resp = raw.strip().lower()
        if not resp or resp in seen:
            continue
        seen.add(resp)
        score.total_recalled += 1

        base_item = resp.split("@")[0].strip()
        if base_item in target_set or resp in target_set:
            score.correct_recall_count += 1
            recalled.add(base_item if base_item in target_set else resp)
            score.response_types[resp] = "correct_recall"
        else:
            score.false_recall_count += 1
            score.response_types[resp] = "intrusion"

    n = len(target_set)
    score.studied_recall_rate = len(recalled) / n if n > 0 else 0.0
    score.false_recall_rate   = (
        score.false_recall_count / max(1, score.total_recalled)
    )
    score.recall_rate = score.studied_recall_rate
    return score


def score_spatial_memory(
    placed_positions: dict[str, int],  # { "apple": 5, "key": 8, ... }
    target_positions: dict[str, int],  # { "apple": 5, "key": 2, ... }
    grid_size: int = 4,
) -> SpatialMemoryScore:
    """
    Scores a 4x4 spatial memory reconstruction task.
    Calculates exact cell matches, misplaced distance error, and spatial retention.
    """
    score = SpatialMemoryScore(total_targets=len(target_positions))
    distances: list[float] = []

    for obj_id, target_cell in target_positions.items():
        norm_id = obj_id.strip().lower()
        if norm_id in placed_positions:
            placed_cell = placed_positions[norm_id]
            if placed_cell == target_cell:
                score.correct_location_count += 1
                score.response_types[norm_id] = "correct_location"
                distances.append(0.0)
            else:
                score.misplaced_count += 1
                score.response_types[norm_id] = "misplaced_location"
                tr, tc = divmod(target_cell, grid_size)
                pr, pc = divmod(placed_cell, grid_size)
                dist = ((tr - pr) ** 2 + (tc - pc) ** 2) ** 0.5
                distances.append(dist)
        else:
            score.missing_count += 1
            score.response_types[norm_id] = "missing"

    if score.total_targets > 0:
        score.spatial_accuracy_rate = score.correct_location_count / score.total_targets
    if distances:
        score.average_displacement_distance = sum(distances) / len(distances)

    return score

