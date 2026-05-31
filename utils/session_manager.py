"""
Session History Manager — in-memory prediction history using Flask sessions.

Stores prediction results in the Flask session (server-side cookie) with
a configurable maximum history length. Provides aggregate statistics
for the session dashboard.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from config import Config

logger = logging.getLogger(__name__)

_SESSION_KEY = "prediction_history"
_MAX_ENTRIES = Config.MAX_HISTORY_ENTRIES


def add_prediction(session: dict, prediction_data: dict) -> None:
    """
    Add a prediction result to the session history.

    Maintains a rolling window of the most recent entries, dropping
    the oldest when the maximum is exceeded.

    Args:
        session: Flask session dict.
        prediction_data: Serialized PredictionResult (from .to_dict()).
    """
    history: List[dict] = session.get(_SESSION_KEY, [])
    history.insert(0, prediction_data)  # Newest first

    if len(history) > _MAX_ENTRIES:
        history = history[:_MAX_ENTRIES]

    session[_SESSION_KEY] = history
    session.modified = True
    logger.debug("Session history: %d entries", len(history))


def get_history(session: dict) -> List[dict]:
    """
    Retrieve the full prediction history for the current session.

    Args:
        session: Flask session dict.

    Returns:
        List of prediction dicts, newest first. Empty list if no history.
    """
    return session.get(_SESSION_KEY, [])


def get_prediction_by_id(
    session: dict, prediction_id: str
) -> Optional[dict]:
    """
    Find a specific prediction by its ID.

    Args:
        session: Flask session dict.
        prediction_id: The 8-char prediction UUID.

    Returns:
        Prediction dict if found, None otherwise.
    """
    for entry in get_history(session):
        if entry.get("prediction_id") == prediction_id:
            return entry
    return None


def clear_history(session: dict) -> int:
    """
    Clear all prediction history from the session.

    Args:
        session: Flask session dict.

    Returns:
        Number of entries that were cleared.
    """
    history = session.get(_SESSION_KEY, [])
    count = len(history)
    session[_SESSION_KEY] = []
    session.modified = True
    logger.info("Cleared %d history entries", count)
    return count


def get_statistics(session: dict) -> Dict[str, Any]:
    """
    Compute aggregate statistics from session history.

    Returns:
        Dict with keys: total_scans, benign_count, malignant_count,
        benign_pct, malignant_pct, avg_confidence, last_scan_time.
    """
    history = get_history(session)
    total = len(history)

    if total == 0:
        return {
            "total_scans": 0,
            "benign_count": 0,
            "malignant_count": 0,
            "benign_pct": 0,
            "malignant_pct": 0,
            "avg_confidence": 0,
            "last_scan_time": None,
        }

    benign = sum(1 for h in history if h.get("risk_level") == "Benign")
    malignant = total - benign
    avg_conf = sum(h.get("confidence", 0) for h in history) / total

    return {
        "total_scans": total,
        "benign_count": benign,
        "malignant_count": malignant,
        "benign_pct": round((benign / total) * 100, 1) if total else 0,
        "malignant_pct": round((malignant / total) * 100, 1) if total else 0,
        "avg_confidence": round(avg_conf, 1),
        "last_scan_time": history[0].get("timestamp") if history else None,
    }
