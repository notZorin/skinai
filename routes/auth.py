"""
Authentication routes — Login, registration, and logout.
"""

from __future__ import annotations

import logging
from urllib.parse import urlparse

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from models.user import User

logger = logging.getLogger(__name__)

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Render login page and handle authentication."""
    if current_user.is_authenticated:
        return redirect(url_for("home.index"))

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        remember = request.form.get("remember", False) == "on"

        if not email or not password:
            flash("Please enter both email and password.", "error")
            return redirect(url_for("auth.login"))

        user = User.get_by_email(email)

        if user is None or not user.check_password(password):
            flash("Invalid email or password.", "error")
            return redirect(url_for("auth.login"))

        login_user(user, remember=remember)
        logger.info("User logged in: %s", user.email)

        next_page = request.args.get("next")
        if not next_page or urlparse(next_page).netloc != "":
            next_page = url_for("home.index")

        return redirect(next_page)

    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Render registration page and handle user creation."""
    if current_user.is_authenticated:
        return redirect(url_for("home.index"))

    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if not all([username, email, password, confirm_password]):
            flash("All fields are required.", "error")
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters long.", "error")
            return redirect(url_for("auth.register"))

        if User.get_by_email(email) or User.get_by_username(username):
            flash("Email or username is already registered.", "error")
            return redirect(url_for("auth.register"))

        try:
            User.create(username, email, password)
            logger.info("New user registered: %s", email)
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("auth.login"))

        except Exception as exc:
            logger.error("Registration error: %s", exc)
            flash("An unexpected error occurred. Please try again.", "error")
            return redirect(url_for("auth.register"))

    return render_template("register.html")


@auth_bp.route("/logout")
@login_required
def logout():
    """Log out the current user."""
    logger.info("User logged out: %s", current_user.email)
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("home.index"))
