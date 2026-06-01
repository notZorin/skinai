"""
Configuration module for the Skin Cancer Detection Platform.

Centralizes all application settings with sensible defaults
and environment-variable overrides for production deployments.
"""

import os
from typing import Dict, Set


class Config:
    """Application configuration with environment-variable overrides."""

    # ── Flask Core ──────────────────────────────────────────────────────
    SECRET_KEY: str = os.environ.get(
        "SECRET_KEY", "skinai-dev-key-change-in-production"
    )
    MAX_CONTENT_LENGTH: int = 16 * 1024 * 1024  # 16 MB upload limit
    # ── Database ────────────────────────────────────────────────────────
    MYSQL_HOST: str = os.environ.get("MYSQL_HOST", "127.0.0.1")
    MYSQL_USER: str = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD: str = os.environ.get("MYSQL_PASSWORD", "")
    MYSQL_DB: str = os.environ.get("MYSQL_DB", "skinai")

    # ── File Upload ─────────────────────────────────────────────────────
    UPLOAD_FOLDER: str = os.path.join("static", "uploads")
    ALLOWED_EXTENSIONS: Set[str] = {"png", "jpg", "jpeg", "bmp", "webp"}

    # ── AI Model ────────────────────────────────────────────────────────
    MODEL_PATH: str = os.environ.get(
        "MODEL_PATH", os.path.join("model", "vgg16_malignant_benign.h5")
    )
    IMG_SIZE: tuple = (224, 224)

    # ── Binary classification — 2-class label mapping ───────────────────
    # Maps model output indices to clinical diagnosis metadata.
    CLASS_LABELS: Dict[int, dict] = {
        0: {
            "name": "Benign",
            "abbr": "benign",
            "risk": "Benign",
            "risk_level": "Benign",
            "description": (
                "The lesion appears to be benign (non-cancerous). Benign skin "
                "lesions include moles, seborrheic keratoses, and other harmless "
                "growths. While likely not dangerous, regular skin checks are "
                "still recommended."
            ),
        },
        1: {
            "name": "Malignant",
            "abbr": "malignant",
            "risk": "Malignant",
            "risk_level": "Malignant",
            "description": (
                "The lesion shows characteristics associated with malignancy "
                "(skin cancer). This may include melanoma, basal cell carcinoma, "
                "or squamous cell carcinoma. Immediate consultation with a "
                "dermatologist is strongly recommended."
            ),
        },
    }

    # ── Session ─────────────────────────────────────────────────────────
    SESSION_TYPE: str = "filesystem"
    MAX_HISTORY_ENTRIES: int = 20
