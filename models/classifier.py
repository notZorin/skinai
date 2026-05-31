"""
Skin Lesion Classifier — AI inference engine.

Supports two modes:
  1. **Real model**: Loads a VGG16-based Keras .h5 model for production inference.
  2. **Mock model**: Generates realistic, deterministic predictions based on
     image content hashing — perfect for development and demos.

The classifier automatically falls back to mock mode when no .h5 weights
are found, allowing the platform to run without TensorFlow installed.
"""

from __future__ import annotations

import hashlib
import logging
import os
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

from config import Config

logger = logging.getLogger(__name__)


# ── Data Structures ─────────────────────────────────────────────────────────

@dataclass
class PredictionResult:
    """Immutable container for a single inference result."""

    prediction_id: str
    class_index: int
    class_name: str
    class_abbr: str
    confidence: float
    risk_level: str          # "Benign" | "Malignant"
    risk_detail: str         # e.g. "Pre-cancerous"
    description: str
    all_probabilities: Dict[str, float]   # class_name → probability
    image_path: str
    timestamp: str
    inference_time_ms: float

    def to_dict(self) -> dict:
        """Serialize for session storage."""
        return {
            "prediction_id": self.prediction_id,
            "class_index": self.class_index,
            "class_name": self.class_name,
            "class_abbr": self.class_abbr,
            "confidence": self.confidence,
            "risk_level": self.risk_level,
            "risk_detail": self.risk_detail,
            "description": self.description,
            "all_probabilities": self.all_probabilities,
            "image_path": self.image_path,
            "timestamp": self.timestamp,
            "inference_time_ms": self.inference_time_ms,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "PredictionResult":
        """Deserialize from session storage."""
        return cls(**data)


# ── Classifier ──────────────────────────────────────────────────────────────

class SkinLesionClassifier:
    """
    Unified skin lesion classifier with automatic model detection.

    Usage::

        classifier = SkinLesionClassifier()
        result = classifier.predict("path/to/dermoscopy_image.jpg")
        print(result.class_name, result.confidence)
    """

    def __init__(self, model_path: Optional[str] = None) -> None:
        self._model_path = model_path or Config.MODEL_PATH
        self._model = None
        self._using_mock = True
        self._class_labels = Config.CLASS_LABELS
        self._img_size = Config.IMG_SIZE
        self._load_model()

    # ── Model Loading ───────────────────────────────────────────────────

    def _load_model(self) -> None:
        """Attempt to load a real Keras model; fall back to mock."""
        if os.path.exists(self._model_path):
            try:
                from tensorflow.keras.models import load_model  # type: ignore

                self._model = load_model(self._model_path)
                self._using_mock = False
                logger.info(
                    "Loaded real model from %s", self._model_path
                )
                return
            except ImportError:
                logger.warning(
                    "TensorFlow not installed — falling back to mock model."
                )
            except Exception as exc:
                logger.error(
                    "Failed to load model from %s: %s",
                    self._model_path,
                    exc,
                )
        else:
            logger.info(
                "No model file at %s — using mock inference engine.",
                self._model_path,
            )

        self._using_mock = True

    @property
    def is_mock(self) -> bool:
        """Whether the classifier is running in mock mode."""
        return self._using_mock

    # ── Preprocessing ───────────────────────────────────────────────────

    def _preprocess_image(self, filepath: str) -> np.ndarray:
        """
        Load and preprocess an image for VGG16 inference.

        Args:
            filepath: Absolute or relative path to the image file.

        Returns:
            Preprocessed numpy array of shape (1, 224, 224, 3).

        Raises:
            FileNotFoundError: If the image file does not exist.
            ValueError: If the image cannot be processed.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Image not found: {filepath}")

        try:
            img = Image.open(filepath).convert("RGB")
            img = img.resize(self._img_size, Image.Resampling.LANCZOS)
            img_array = np.array(img, dtype=np.float32) / 255.0
            return np.expand_dims(img_array, axis=0)
        except Exception as exc:
            raise ValueError(f"Image preprocessing failed: {exc}") from exc

    # ── Inference ───────────────────────────────────────────────────────

    def predict(self, filepath: str) -> PredictionResult:
        """
        Run inference on a dermoscopy image.

        Args:
            filepath: Path to the uploaded image.

        Returns:
            PredictionResult with classification details.
        """
        start = time.perf_counter()

        if self._using_mock:
            probabilities = self._mock_predict(filepath)
        else:
            preprocessed = self._preprocess_image(filepath)
            raw_output = self._model.predict(preprocessed, verbose=0)
            # Handle both sigmoid (1 output) and softmax (2 outputs)
            if raw_output.shape[-1] == 1:
                # Sigmoid output: single probability for malignant
                mal_prob = float(raw_output[0][0])
                probabilities = [1.0 - mal_prob, mal_prob]
            else:
                probabilities = raw_output[0].tolist()

        elapsed_ms = (time.perf_counter() - start) * 1000

        return self._build_result(filepath, probabilities, elapsed_ms)

    def _mock_predict(self, filepath: str) -> List[float]:
        """
        Generate deterministic, realistic predictions from image hash.

        The mock engine hashes the file contents so the same image always
        produces the same prediction, making demos reproducible.
        """
        file_hash = self._hash_file(filepath)
        rng = np.random.RandomState(int(file_hash, 16) % (2**31))

        # Generate a realistic binary probability distribution
        raw = rng.dirichlet(alpha=[0.3] * 2)

        # Amplify the dominant class for a more realistic output
        dominant_idx = int(file_hash, 16) % 2
        raw[dominant_idx] += rng.uniform(0.3, 0.6)

        # Normalize to sum to 1.0
        total = raw.sum()
        probabilities = (raw / total).tolist()

        return probabilities

    @staticmethod
    def _hash_file(filepath: str) -> str:
        """Compute MD5 hash of a file's contents."""
        hasher = hashlib.md5()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    # ── Result Building ─────────────────────────────────────────────────

    def _build_result(
        self,
        filepath: str,
        probabilities: List[float],
        inference_time_ms: float,
    ) -> PredictionResult:
        """Construct a PredictionResult from raw probability vector."""
        class_index = int(np.argmax(probabilities))
        label_info = self._class_labels[class_index]

        all_probs = {
            self._class_labels[i]["name"]: round(probabilities[i] * 100, 2)
            for i in range(len(probabilities))
        }

        return PredictionResult(
            prediction_id=str(uuid.uuid4())[:8],
            class_index=class_index,
            class_name=label_info["name"],
            class_abbr=label_info["abbr"],
            confidence=round(probabilities[class_index] * 100, 2),
            risk_level=label_info["risk_level"],
            risk_detail=label_info["risk"],
            description=label_info["description"],
            all_probabilities=all_probs,
            image_path=filepath,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            inference_time_ms=round(inference_time_ms, 2),
        )
