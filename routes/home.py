"""
Home route — Dashboard and landing page.

Displays the platform overview, AI methodology explanation,
ABCDE criteria educational cards, and session statistics.
"""

from __future__ import annotations

from flask import Blueprint, render_template, session

from utils.session_manager import get_statistics

home_bp = Blueprint("home", __name__)


@home_bp.route("/")
def index():
    """Render the home / dashboard page."""
    stats = get_statistics(session)
    return render_template("home.html", stats=stats)
