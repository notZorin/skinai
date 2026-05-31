"""
Analysis route — Image upload portal and inference trigger.

Handles drag-and-drop file upload, validates images, runs
inference through the classifier, stores results in session,
and redirects to the results page.
"""

from __future__ import annotations

import logging

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import login_required

from models.classifier import SkinLesionClassifier
from models.explainability import ExplainabilityEngine
from utils.image_processing import save_upload, validate_image
from utils.session_manager import add_prediction

logger = logging.getLogger(__name__)

analysis_bp = Blueprint("analysis", __name__)

# Module-level singletons (initialized once)
_classifier: SkinLesionClassifier | None = None
_explainer: ExplainabilityEngine | None = None


def _get_classifier() -> SkinLesionClassifier:
    """Lazy-init the classifier singleton."""
    global _classifier
    if _classifier is None:
        _classifier = SkinLesionClassifier()
    return _classifier


def _get_explainer() -> ExplainabilityEngine:
    """Lazy-init the explainability engine singleton."""
    global _explainer
    if _explainer is None:
        _explainer = ExplainabilityEngine()
    return _explainer


@analysis_bp.route("/analysis")
@login_required
def analysis_page():
    """Render the upload / analysis portal."""
    classifier = _get_classifier()
    return render_template("analysis.html", is_mock=classifier.is_mock)


@analysis_bp.route("/analysis", methods=["POST"])
@login_required
def analyze():
    """Handle image upload, validate, run inference, redirect to results."""
    # 1. Check file presence
    if "image" not in request.files:
        flash("No file was selected. Please choose an image to analyze.", "error")
        return redirect(url_for("analysis.analysis_page"))

    file = request.files["image"]

    # 2. Validate
    is_valid, error_msg = validate_image(file)
    if not is_valid:
        flash(error_msg, "error")
        return redirect(url_for("analysis.analysis_page"))

    try:
        # 3. Save upload
        filepath = save_upload(file)

        # 4. Run inference
        classifier = _get_classifier()
        result = classifier.predict(filepath)

        # 5. Generate explanation
        explainer = _get_explainer()
        explanation = explainer.explain(result)

        # 6. Store in session
        prediction_data = result.to_dict()
        prediction_data["explanation"] = explanation.to_dict()
        add_prediction(session, prediction_data)

        # 7. Redirect to results
        return redirect(
            url_for("results.results_page", prediction_id=result.prediction_id)
        )

    except FileNotFoundError as exc:
        logger.error("File not found during analysis: %s", exc)
        flash("The uploaded file could not be found. Please try again.", "error")
        return redirect(url_for("analysis.analysis_page"))

    except ValueError as exc:
        logger.error("Image processing error: %s", exc)
        flash(str(exc), "error")
        return redirect(url_for("analysis.analysis_page"))

    except Exception as exc:
        logger.exception("Unexpected error during analysis")
        flash(
            "An unexpected error occurred during analysis. Please try again.",
            "error",
        )
        return redirect(url_for("analysis.analysis_page"))
