"""
Image Processing Utilities — validation, upload handling, and metadata.

Provides comprehensive image validation including file extension checks,
MIME type verification, corruption detection via PIL, and secure file naming.
"""

from __future__ import annotations

import os
import uuid
import logging
from typing import Optional, Set, Tuple

from PIL import Image
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from config import Config

logger = logging.getLogger(__name__)

# MIME types considered safe for upload
_SAFE_MIMES: Set[str] = {
    "image/jpeg",
    "image/png",
    "image/bmp",
    "image/webp",
}


def validate_image(
    file: FileStorage,
    allowed_extensions: Optional[Set[str]] = None,
    max_size_bytes: Optional[int] = None,
) -> Tuple[bool, str]:
    """
    Validate an uploaded image file comprehensively.

    Checks performed:
      1. File presence and filename validity.
      2. Extension against the allow-list.
      3. MIME type verification.
      4. File size limit.
      5. PIL open test to detect corruption.

    Args:
        file: Werkzeug FileStorage from the upload form.
        allowed_extensions: Override for Config.ALLOWED_EXTENSIONS.
        max_size_bytes: Override for Config.MAX_CONTENT_LENGTH.

    Returns:
        Tuple of (is_valid: bool, error_message: str).
        If valid, error_message is an empty string.
    """
    extensions = allowed_extensions or Config.ALLOWED_EXTENSIONS
    max_size = max_size_bytes or Config.MAX_CONTENT_LENGTH

    # 1. Presence check
    if file is None or file.filename is None or file.filename.strip() == "":
        return False, "No file was uploaded. Please select an image."

    filename = file.filename.strip()

    # 2. Extension check
    if "." not in filename:
        return False, "File has no extension. Supported formats: JPG, PNG, BMP, WebP."

    ext = filename.rsplit(".", 1)[1].lower()
    if ext not in extensions:
        supported = ", ".join(sorted(e.upper() for e in extensions))
        return False, f"Unsupported format '.{ext}'. Supported: {supported}."

    # 3. MIME type check
    if file.content_type and file.content_type not in _SAFE_MIMES:
        return False, (
            f"Invalid MIME type '{file.content_type}'. "
            "Please upload a valid image file."
        )

    # 4. Size check (read position, then reset)
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    if file_size > max_size:
        max_mb = max_size / (1024 * 1024)
        actual_mb = file_size / (1024 * 1024)
        return False, (
            f"File too large ({actual_mb:.1f} MB). "
            f"Maximum allowed: {max_mb:.0f} MB."
        )

    if file_size == 0:
        return False, "The uploaded file is empty."

    # 5. PIL corruption check
    try:
        img = Image.open(file)
        img.verify()  # Validates structure without full decode
        file.seek(0)  # Reset for subsequent reads
    except Exception:
        file.seek(0)
        return False, (
            "The file appears to be corrupted or is not a valid image. "
            "Please try a different file."
        )

    return True, ""


def save_upload(
    file: FileStorage,
    upload_folder: Optional[str] = None,
) -> str:
    """
    Save an uploaded file to disk with a UUID-prefixed secure name.

    Args:
        file: Validated Werkzeug FileStorage.
        upload_folder: Override for Config.UPLOAD_FOLDER.

    Returns:
        Relative path to the saved file (e.g., 'static/uploads/a1b2c3d4_image.jpg').

    Raises:
        OSError: If the directory cannot be created or file cannot be written.
    """
    folder = upload_folder or Config.UPLOAD_FOLDER
    os.makedirs(folder, exist_ok=True)

    original_name = secure_filename(file.filename or "upload.jpg")
    unique_name = f"{uuid.uuid4().hex[:8]}_{original_name}"
    filepath = os.path.join(folder, unique_name)

    file.save(filepath)
    logger.info("Saved upload to %s (%d bytes)", filepath, os.path.getsize(filepath))

    return filepath


def get_image_metadata(filepath: str) -> dict:
    """
    Extract display-friendly metadata from a saved image.

    Args:
        filepath: Path to the image file on disk.

    Returns:
        Dict with keys: width, height, format, file_size_kb, file_size_display.
    """
    try:
        file_size = os.path.getsize(filepath)
        with Image.open(filepath) as img:
            width, height = img.size
            fmt = img.format or "Unknown"

        if file_size >= 1024 * 1024:
            size_display = f"{file_size / (1024 * 1024):.1f} MB"
        else:
            size_display = f"{file_size / 1024:.1f} KB"

        return {
            "width": width,
            "height": height,
            "format": fmt,
            "file_size_kb": round(file_size / 1024, 1),
            "file_size_display": size_display,
        }
    except Exception as exc:
        logger.warning("Failed to read image metadata for %s: %s", filepath, exc)
        return {
            "width": 0,
            "height": 0,
            "format": "Unknown",
            "file_size_kb": 0,
            "file_size_display": "Unknown",
        }
