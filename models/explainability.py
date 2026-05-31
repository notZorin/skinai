"""
AI Explainability Engine — Clinical interpretation of model predictions.

Provides user-friendly, medically contextualized explanations of why the
model reached its conclusion. Based on the ABCDE criteria of dermoscopy:
  A — Asymmetry
  B — Border irregularity
  C — Color variation
  D — Diameter
  E — Evolution

All explanations include prominent disclaimers that this is an educational
screening aid and not a substitute for professional medical diagnosis.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


# ── Data Structures ─────────────────────────────────────────────────────────

@dataclass
class ExplanationResult:
    """Structured explanation of a model prediction."""

    class_name: str
    confidence_level: str         # "High" / "Moderate" / "Low"
    confidence_interpretation: str
    key_features: List[Dict[str, str]]
    risk_factors: List[str]
    clinical_context: str
    recommended_actions: List[str]
    abcde_relevance: Dict[str, str]

    def to_dict(self) -> dict:
        """Serialize for template rendering."""
        return {
            "class_name": self.class_name,
            "confidence_level": self.confidence_level,
            "confidence_interpretation": self.confidence_interpretation,
            "key_features": self.key_features,
            "risk_factors": self.risk_factors,
            "clinical_context": self.clinical_context,
            "recommended_actions": self.recommended_actions,
            "abcde_relevance": self.abcde_relevance,
        }


# ── Explainability Engine ──────────────────────────────────────────────────

class ExplainabilityEngine:
    """
    Generates clinically-grounded explanations for skin lesion predictions.

    This engine maps model outputs to dermatological criteria,
    providing users with educational context about what visual features
    are associated with each diagnosis category.
    """

    # Per-class clinical feature mappings
    _CLASS_FEATURES: Dict[str, Dict] = {
        "Benign": {
            "features": [
                {
                    "name": "Symmetry",
                    "detail": (
                        "The model evaluates bilateral symmetry — benign lesions "
                        "typically show a symmetric shape when divided along "
                        "any axis, indicating regular, controlled growth."
                    ),
                    "icon": "symmetry",
                },
                {
                    "name": "Uniform Color",
                    "detail": (
                        "Homogeneous pigmentation (single shade of brown or tan) "
                        "throughout the lesion is a reassuring sign of a benign "
                        "growth pattern."
                    ),
                    "icon": "palette",
                },
                {
                    "name": "Regular Border",
                    "detail": (
                        "Smooth, well-defined, round or oval borders with "
                        "clear demarcation from surrounding skin suggest "
                        "a non-cancerous lesion."
                    ),
                    "icon": "border",
                },
            ],
            "risk_factors": [
                "UV exposure may increase number of skin lesions",
                "Genetic factors can influence lesion development",
                "Age-related skin changes are normal",
                "Monitor any benign lesion for changes over time",
            ],
            "clinical_context": (
                "Benign skin lesions are extremely common and include moles, "
                "seborrheic keratoses, dermatofibromas, and other harmless "
                "growths. While not dangerous, any lesion that changes in size, "
                "shape, or color should be evaluated by a dermatologist."
            ),
            "recommended_actions": [
                "No urgent medical intervention required",
                "Routine monitoring during annual skin checks",
                "Apply the ABCDE self-exam criteria monthly",
                "Consult a dermatologist if any changes are noted",
            ],
        },
        "Malignant": {
            "features": [
                {
                    "name": "Asymmetry",
                    "detail": (
                        "The model evaluates bilateral asymmetry — malignant "
                        "lesions typically show asymmetric shape when divided "
                        "along any axis, indicating irregular cell growth."
                    ),
                    "icon": "symmetry",
                },
                {
                    "name": "Border Irregularity",
                    "detail": (
                        "Irregular, ragged, notched, or blurred borders where "
                        "the lesion fades into surrounding skin are associated "
                        "with malignancy."
                    ),
                    "icon": "border",
                },
                {
                    "name": "Color Variation",
                    "detail": (
                        "Multiple colors (brown, black, red, white, blue) "
                        "within a single lesion indicate heterogeneous cell "
                        "populations and raise concern for malignancy."
                    ),
                    "icon": "palette",
                },
            ],
            "risk_factors": [
                "UV radiation exposure (intermittent intense exposure)",
                "Multiple atypical moles",
                "Family history of skin cancer",
                "Fair skin, light eyes, red/blonde hair",
                "History of severe sunburns",
                "Immunosuppression",
            ],
            "clinical_context": (
                "Malignant skin lesions include melanoma, basal cell carcinoma, "
                "and squamous cell carcinoma. Early detection is critical — "
                "early-stage skin cancers have survival rates exceeding 95%. "
                "The ABCDE criteria (Asymmetry, Border, Color, Diameter, "
                "Evolution) are the gold standard for clinical screening."
            ),
            "recommended_actions": [
                "URGENT: Seek immediate dermatological evaluation",
                "A biopsy is strongly recommended for definitive diagnosis",
                "Do not delay — early detection saves lives",
                "Avoid sun exposure to the affected area",
                "Document the lesion and any recent changes",
            ],
        },
    }



    # ── ABCDE criteria templates ────────────────────────────────────────

    _ABCDE_CRITERIA: Dict[str, Dict[str, str]] = {
        "Malignant": {
            "A — Asymmetry": "Malignant lesions often show significant asymmetry in shape, color, or structure.",
            "B — Border": "Irregular, ragged, or blurred borders are more common in malignant lesions.",
            "C — Color": "Multiple colors or uneven color distribution raises concern for malignancy.",
            "D — Diameter": "Lesions larger than 6 mm (pencil eraser size) warrant closer examination.",
            "E — Evolution": "Any change in size, shape, color, or symptoms over time is a warning sign.",
        },
        "Benign": {
            "A — Asymmetry": "Benign lesions tend to be symmetric when divided along their central axis.",
            "B — Border": "Smooth, well-defined borders are typical of benign growths.",
            "C — Color": "Uniform, single-shade coloration is a reassuring feature.",
            "D — Diameter": "Small, stable size is generally associated with benign conditions.",
            "E — Evolution": "Stability over time (no changes) is a positive indicator.",
        },
    }

    def explain(self, prediction_result) -> ExplanationResult:
        """
        Generate a clinical explanation for a prediction.

        Args:
            prediction_result: A PredictionResult (or dict with same keys).

        Returns:
            ExplanationResult with all explanation components.
        """
        # Support both PredictionResult objects and dicts
        if isinstance(prediction_result, dict):
            class_name = prediction_result["class_name"]
            confidence = prediction_result["confidence"]
            risk_level = prediction_result["risk_level"]
        else:
            class_name = prediction_result.class_name
            confidence = prediction_result.confidence
            risk_level = prediction_result.risk_level

        # Confidence interpretation
        if confidence >= 80:
            conf_level = "High"
            conf_interp = (
                f"The model shows {confidence}% confidence in this classification. "
                "High confidence suggests strong feature alignment with known "
                "patterns for this diagnosis category, but clinical confirmation "
                "is always recommended."
            )
        elif confidence >= 50:
            conf_level = "Moderate"
            conf_interp = (
                f"At {confidence}% confidence, the model identified features "
                "consistent with this category but with some uncertainty. "
                "This may indicate overlapping features with other diagnoses. "
                "Professional evaluation is strongly recommended."
            )
        else:
            conf_level = "Low"
            conf_interp = (
                f"The model's {confidence}% confidence indicates significant "
                "uncertainty. The image may contain features common to multiple "
                "diagnosis categories. A dermatological consultation is essential "
                "for accurate diagnosis."
            )

        # Retrieve class-specific data
        class_data = self._CLASS_FEATURES.get(class_name, {})
        features = class_data.get("features", [])
        risk_factors = class_data.get("risk_factors", [])
        clinical_context = class_data.get("clinical_context", "")
        recommended_actions = class_data.get("recommended_actions", [])

        # ABCDE relevance
        abcde = self._ABCDE_CRITERIA.get(risk_level, self._ABCDE_CRITERIA["Benign"])

        return ExplanationResult(
            class_name=class_name,
            confidence_level=conf_level,
            confidence_interpretation=conf_interp,
            key_features=features,
            risk_factors=risk_factors,
            clinical_context=clinical_context,
            recommended_actions=recommended_actions,
            abcde_relevance=abcde,
        )
