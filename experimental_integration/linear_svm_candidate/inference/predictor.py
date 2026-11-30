from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import joblib
import numpy as np

from ..preprocessing.preprocessor import prepare_message


FROZEN_THRESHOLD = 0.1456
DEFAULT_PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_MODEL_PATH = (
    DEFAULT_PROJECT_ROOT
    / "models"
    / "experiments"
    / "stage4d_20261129"
    / "linear_svm.joblib"
)


@dataclass(frozen=True)
class CandidatePrediction:
    label: str
    phishing_score: float
    threshold: float
    is_phishing: bool
    supporting_terms: tuple[str, ...]
    opposing_terms: tuple[str, ...]


class LinearSVMCandidate:
    """Load and use only the selected experimental Linear SVM artifact."""

    def __init__(
        self,
        model_path: str | Path = DEFAULT_MODEL_PATH,
        threshold: float = FROZEN_THRESHOLD,
    ) -> None:
        model_path = Path(model_path)
        if not model_path.is_file():
            raise FileNotFoundError(f"Linear SVM candidate artifact not found: {model_path}")
        if (
            isinstance(threshold, bool)
            or not isinstance(threshold, (int, float, np.integer, np.floating))
            or not np.isfinite(threshold)
            or float(threshold) != FROZEN_THRESHOLD
        ):
            raise ValueError(f"threshold is frozen at {FROZEN_THRESHOLD}")

        self.model_path = model_path
        self.pipeline = joblib.load(model_path)

        if not hasattr(self.pipeline, "predict_proba"):
            raise RuntimeError("Candidate artifact does not provide calibrated probabilities")
        if not hasattr(self.pipeline, "named_steps"):
            raise RuntimeError("Candidate artifact is not a named pipeline")
        if self.pipeline.classes_.tolist() != [0, 1]:
            raise RuntimeError(
                "Candidate artifact does not provide binary classes in order [0, 1]"
            )

    @property
    def threshold(self) -> float:
        return FROZEN_THRESHOLD

    @staticmethod
    def threshold_label(score: float, threshold: float) -> str:
        if not np.isfinite(score):
            raise ValueError("model score must be finite")
        return "phishing" if score >= threshold else "legitimate"

    def predict(self, message: str, subject: str | None = None) -> CandidatePrediction:
        text = prepare_message(message, subject)
        scores = self.pipeline.predict_proba([text])[0]
        phishing_column = list(self.pipeline.classes_).index(1)
        score = float(scores[phishing_column])
        label = self.threshold_label(score, self.threshold)
        supporting, opposing = self._supporting_terms(text)
        return CandidatePrediction(
            label=label,
            phishing_score=score,
            threshold=self.threshold,
            is_phishing=label == "phishing",
            supporting_terms=supporting,
            opposing_terms=opposing,
        )

    def predict_many(self, messages: Iterable[str]) -> list[CandidatePrediction]:
        return [self.predict(message) for message in messages]

    def _supporting_terms(
        self,
        text: str,
        limit: int = 5,
    ) -> tuple[tuple[str, ...], tuple[str, ...]]:
        vectorizer = self.pipeline.named_steps.get("tfidf")
        classifier = self.pipeline.named_steps.get("classifier")
        if (
            vectorizer is None
            or classifier is None
            or not hasattr(classifier, "calibrated_classifiers_")
        ):
            return (), ()

        features = vectorizer.transform([text])
        feature_names = np.asarray(vectorizer.get_feature_names_out())
        coefficients = []
        for calibrated in classifier.calibrated_classifiers_:
            estimator = getattr(calibrated, "estimator", None)
            coef = getattr(estimator, "coef_", None)
            if coef is not None:
                coefficients.append(np.asarray(coef).reshape(-1))
        if not coefficients:
            return (), ()

        mean_coef = np.mean(coefficients, axis=0)
        present = features.tocoo()
        present_names = feature_names[present.col]
        present_weights = np.asarray(present.data) * mean_coef[present.col]

        supporting_indices = [
            index for index, weight in enumerate(present_weights) if weight > 0
        ]
        opposing_indices = [
            index for index, weight in enumerate(present_weights) if weight < 0
        ]
        supporting_indices.sort(
            key=lambda index: (
                -float(present_weights[index]),
                str(present_names[index]),
            )
        )
        opposing_indices.sort(
            key=lambda index: (
                float(present_weights[index]),
                str(present_names[index]),
            )
        )
        supporting_names = tuple(
            str(present_names[index]) for index in supporting_indices[:limit]
        )
        opposing_names = tuple(
            str(present_names[index]) for index in opposing_indices[:limit]
        )
        return supporting_names, opposing_names
