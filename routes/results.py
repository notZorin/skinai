"""
Results route — Diagnosis display and session history.

Renders individual prediction results with confidence gauges,
probability breakdowns, and AI explainability panels.
Also manages session history listing and clearing.
"""

from __future__ import annotations

import logging

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    session,
    url_for,
)
from flask_login import login_required

from utils.session_manager import (
    clear_history,
    get_history,
    get_prediction_by_id,
    get_statistics,
)

logger = logging.getLogger(__name__)

results_bp = Blueprint("results", __name__)


@results_bp.route("/results/<prediction_id>")
@login_required
def results_page(prediction_id: str):
    """Render the diagnosis results for a specific prediction."""
    prediction = get_prediction_by_id(session, prediction_id)

    if prediction is None:
        flash(
            "Prediction not found. It may have expired from your session.",
            "warning",
        )
        return redirect(url_for("analysis.analysis_page"))

    # Sort probabilities for display (descending)
    sorted_probs = sorted(
        prediction.get("all_probabilities", {}).items(),
        key=lambda x: x[1],
        reverse=True,
    )

    explanation = prediction.get("explanation", {})

    return render_template(
        "results.html",
        prediction=prediction,
        sorted_probs=sorted_probs,
        explanation=explanation,
    )


@results_bp.route("/history")
@login_required
def history_page():
    """Render the session history page."""
    history = get_history(session)
    stats = get_statistics(session)
    return render_template("history.html", history=history, stats=stats)


@results_bp.route("/history/clear", methods=["POST"])
@login_required
def clear_history_route():
    """Clear all session history and redirect back."""
    count = clear_history(session)
    if count > 0:
        flash(f"Cleared {count} prediction(s) from history.", "info")
    else:
        flash("History is already empty.", "info")
    return redirect(url_for("results.history_page"))
