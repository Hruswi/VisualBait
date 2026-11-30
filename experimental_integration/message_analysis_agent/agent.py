from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

from experimental_integration.linear_svm_candidate.inference.adapter import (
    LinearSVMCandidateAdapter,
)
from experimental_integration.linear_svm_candidate.inference.predictor import (
    FROZEN_THRESHOLD,
)
from src.preprocessing import clean_text, combine_email_text

from .evidence import (
    collect_heuristic_evidence,
    collect_model_evidence,
    strip_non_visible_html,
)


MAX_CHARS = {"email": 20000, "sms": 2000}
MAX_SUBJECT_CHARS = 500


class AgentInputError(ValueError):
    pass


@dataclass(frozen=True)
class AnalysisResponse:
    agent_name: str
    status: str
    classification: str
    phishing_score: float
    threshold: float
    evidence: dict[str, Any]
    warnings: list[str]
    explanation: str
    model_information: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class IsolatedMessageAnalysisAgent:
    agent_name = "visualbait_isolated_message_analysis_agent"

    def __init__(self, adapter: LinearSVMCandidateAdapter | None = None) -> None:
        self.adapter = adapter if adapter is not None else LinearSVMCandidateAdapter()
        candidate_threshold = getattr(self.adapter.candidate, "threshold", None)
        if (
            isinstance(candidate_threshold, bool)
            or not isinstance(candidate_threshold, (int, float))
            or not math.isfinite(candidate_threshold)
            or float(candidate_threshold) != FROZEN_THRESHOLD
        ):
            raise ValueError(
                f"Message Analysis Agent requires the frozen {FROZEN_THRESHOLD} threshold"
            )
        self.threshold = FROZEN_THRESHOLD

    def analyze(
        self,
        message: str,
        channel: str = "sms",
        subject: str | None = None,
    ) -> dict[str, Any]:
        if not isinstance(channel, str) or channel not in ("email", "sms"):
            raise AgentInputError("channel must be 'email' or 'sms'")
        if not isinstance(message, str):
            raise AgentInputError("message must be a string")
        if subject is not None:
            if not isinstance(subject, str):
                raise AgentInputError("subject must be a string or null")
            if len(subject) > MAX_SUBJECT_CHARS:
                raise AgentInputError(
                    f"The subject exceeds {MAX_SUBJECT_CHARS} characters."
                )
        if channel == "sms":
            subject = None
            if not message.strip():
                raise AgentInputError("The message is empty.")
            if len(message) > MAX_CHARS[channel]:
                raise AgentInputError(
                    f"The {channel} message exceeds {MAX_CHARS[channel]} characters."
                )
            original = message
        else:
            if len(message) > MAX_CHARS[channel]:
                raise AgentInputError(
                    f"The email body exceeds {MAX_CHARS[channel]} characters."
                )
            original = combine_email_text(subject, message)
            if not original.strip():
                raise AgentInputError("The message is empty.")
            if len(original) > MAX_CHARS[channel]:
                raise AgentInputError(
                    f"The combined email exceeds {MAX_CHARS[channel]} characters."
                )

        model_message = strip_non_visible_html(message)
        model_subject = (
            strip_non_visible_html(subject)
            if channel == "email" and subject
            else subject
        )
        model_text = (
            combine_email_text(model_subject, model_message)
            if channel == "email"
            else model_message
        )
        if not clean_text(model_text):
            raise AgentInputError("The message is empty after HTML and text preprocessing.")

        prediction = self.adapter.analyse(
            channel,
            model_message,
            subject=model_subject,
        )
        score = float(prediction["phishing_score"])
        classification = str(prediction["label"])
        prediction_threshold = prediction["threshold"]
        if (
            isinstance(prediction_threshold, bool)
            or not isinstance(prediction_threshold, (int, float))
            or not math.isfinite(prediction_threshold)
            or float(prediction_threshold) != self.threshold
        ):
            raise RuntimeError("Candidate prediction did not use the frozen threshold")
        if not math.isfinite(score) or not 0.0 <= score <= 1.0:
            raise RuntimeError("Candidate prediction returned an invalid phishing score")
        expected_classification = (
            "phishing" if score >= self.threshold else "legitimate"
        )
        if classification != expected_classification:
            raise RuntimeError(
                "Candidate prediction label does not match its score and frozen threshold"
            )

        heuristic = collect_heuristic_evidence(original)
        model_evidence = collect_model_evidence(
            prediction["supporting_terms"],
            prediction["opposing_terms"],
        )

        warnings = list(heuristic["warnings"])
        has_heuristic_findings = bool(
            heuristic["context"]
            or heuristic["suspicious_phrases"]
            or heuristic["url_warnings"]
        )
        if classification == "legitimate" and has_heuristic_findings:
            warnings.append(
                "The model classified this message as legitimate, but separate heuristic "
                "indicators were detected. Do not treat this message as automatically safe; "
                "verify the request independently."
            )
        elif not has_heuristic_findings:
            warnings.append(
                "No context indicators, configured suspicious phrase matches, or URL "
                "structural warnings were detected. This does not establish that the message is safe."
            )

        extracted_urls = heuristic["extracted_urls"]
        if extracted_urls:
            warnings.append(
                "One or more actual URLs were extracted; see evidence.extracted_urls. "
                "A URL's presence alone does not establish maliciousness."
            )
            for extracted_url in extracted_urls:
                if extracted_url["scheme"] in ("http", "https"):
                    for note in extracted_url["security_notes"]:
                        warnings.append(f'{extracted_url["url"]}: {note}')
        else:
            warnings.append(
                "No actual URL was detected. Words such as 'link' alone are not extracted URLs."
            )

        if abs(score - self.threshold) <= 0.05:
            warnings.append(
                "The model score is near the classification threshold and should be treated cautiously."
            )

        score_explanation = (
            "The phishing_score is the calibrated model score used with the frozen "
            f"{self.threshold:.4f} classification threshold. It is not a guaranteed "
            "probability of phishing, and it is not the complete risk score for this message."
        )
        if classification == "phishing":
            explanation = (
                "The calibrated Linear SVM score met or exceeded the frozen "
                f"{self.threshold:.4f} threshold "
                "and was classified as phishing. This is a model result, not proof of sender identity "
                f"or intent. {score_explanation}"
            )
        else:
            explanation = (
                "The calibrated Linear SVM score remained below the frozen "
                f"{self.threshold:.4f} threshold "
                "and was classified as legitimate. Automated detection can be wrong; verify "
                f"unexpected requests independently. {score_explanation}"
            )

        evidence = {
            "model": model_evidence,
            "context": heuristic["context"],
            "suspicious_phrases": heuristic["suspicious_phrases"],
            "extracted_urls": extracted_urls,
            "url": heuristic["urls"],
            "url_warnings": heuristic["url_warnings"],
        }
        model_information = {
            "model": "linear_svm",
            "artifact": "models/experiments/stage4d_20261129/linear_svm.joblib",
            "threshold": self.threshold,
            "calibration": "sigmoid",
            "tfidf_features": 50000,
            "ngrams": "unigrams+bigrams",
            "selection_source": (
                "Stage 5 isolated Linear SVM candidate; selection rationale is unresolved. "
                "Stage 4E held-out test was not used for model selection."
            ),
            "test_metrics": {
                "f2": 0.9850,
                "recall": 0.9966,
                "precision": 0.9414,
                "false_negatives": 1,
            },
            "test_metrics_note": (
                "Aggregate model evaluation metrics; not evidence for this message and "
                "not guaranteed email-only performance."
            ),
        }
        return AnalysisResponse(
            agent_name=self.agent_name,
            status="analyzed",
            classification=classification,
            phishing_score=score,
            threshold=self.threshold,
            evidence=evidence,
            warnings=warnings,
            explanation=explanation,
            model_information=model_information,
        ).to_dict()
