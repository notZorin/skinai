"""
SkinAI — Skin Cancer Detection Web Platform.

Application entry point with Flask factory pattern, blueprint
registration, custom error handlers, and logging configuration.

Usage::

    python app.py
"""

from __future__ import annotations

import logging
import os
import sys

from flask import Flask, render_template

from config import Config
from extensions import login_manager, init_db


def create_app() -> Flask:
    """
    Application factory — creates and configures the Flask instance.

    Returns:
        Configured Flask application with all blueprints registered.
    """
    app = Flask(__name__)
    app.config.from_object(Config)

    # ── Database & Login Manager ────────────────────────────────────
    app.config["SECRET_KEY"] = "super-secret-key-dev"
    
    init_db(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        from models.user import User
        return User.get(user_id)

    # ── Logging ─────────────────────────────────────────────────────
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    logger = logging.getLogger(__name__)

    # ── Upload directory ────────────────────────────────────────────
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    logger.info("Upload folder: %s", os.path.abspath(app.config["UPLOAD_FOLDER"]))

    # ── Blueprint registration ──────────────────────────────────────
    from routes.home import home_bp
    from routes.analysis import analysis_bp
    from routes.results import results_bp
    from routes.auth import auth_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(results_bp)
    app.register_blueprint(auth_bp)

    # ── Error handlers ──────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "base.html",
            error_code=404,
            error_title="Page Not Found",
            error_message="The page you're looking for doesn't exist.",
            show_error=True,
        ), 404

    @app.errorhandler(413)
    def file_too_large(error):
        return render_template(
            "base.html",
            error_code=413,
            error_title="File Too Large",
            error_message="The uploaded file exceeds the 16 MB limit.",
            show_error=True,
        ), 413

    @app.errorhandler(500)
    def server_error(error):
        return render_template(
            "base.html",
            error_code=500,
            error_title="Server Error",
            error_message="Something went wrong. Please try again later.",
            show_error=True,
        ), 500

    logger.info("SkinAI platform initialized successfully.")
    return app


# ── Entry Point ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="127.0.0.1", port=5000)
