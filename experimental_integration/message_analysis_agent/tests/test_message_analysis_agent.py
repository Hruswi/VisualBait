import sys
from pathlib import Path
from types import SimpleNamespace

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from experimental_integration.message_analysis_agent.agent import (
    AgentInputError,
    IsolatedMessageAnalysisAgent,
)


class StubAdapter:
    def __init__(self, score):
        self.candidate = SimpleNamespace(threshold=0.1456)
        self.score = score

    def analyse(self, channel, message, subject=None):
        self.last_request = (channel, message, subject)
        label = "phishing" if self.score >= self.candidate.threshold else "legitimate"
        return {
            "classifier": "linear_svm",
            "channel": channel,
            "label": label,
            "is_phishing": label == "phishing",
            "phishing_score": self.score,
            "threshold": self.candidate.threshold,
            "supporting_terms": ["account"],
            "opposing_terms": ["meeting"],
        }


def build_agent(score):
    return IsolatedMessageAnalysisAgent(adapter=StubAdapter(score))


@pytest.fixture(scope="module")
def agent():
    return IsolatedMessageAnalysisAgent()


def assert_structured(result):
    assert set([
        "agent_name",
        "status",
        "classification",
        "phishing_score",
        "threshold",
        "evidence",
        "warnings",
        "explanation",
        "model_information",
    ]) <= set(result)
    assert result["classification"] in ("phishing", "legitimate")
    assert 0.0 <= result["phishing_score"] <= 1.0
    assert result["threshold"] == 0.1456
    assert {
        "model",
        "context",
        "suspicious_phrases",
        "url",
        "url_warnings",
    } <= set(result["evidence"])
    assert "extracted_urls" in result["evidence"]


def test_clear_legitimate_message(agent):
    result = agent.analyze("The lunch meeting has moved to Friday at noon.", "sms")
    assert_structured(result)


def test_clear_phishing_message(agent):
    result = agent.analyze(
        "Urgent: verify your account now or access will be suspended.",
        "sms",
    )
    assert_structured(result)


def test_unseen_email_format(agent):
    result = agent.analyze(
        "Please review the attached invoice and confirm the payment.",
        "email",
        "Invoice action required",
    )
    assert_structured(result)
    assert result["model_information"]["threshold"] == 0.1456


def test_short_message(agent):
    assert_structured(agent.analyze("Hello.", "sms"))


def test_long_message(agent):
    text = "This is a routine project update. " * 40
    assert_structured(agent.analyze(text, "sms"))


def test_empty_message(agent):
    with pytest.raises(AgentInputError, match="empty"):
        agent.analyze("   ", "sms")


def test_whitespace_only_message(agent):
    with pytest.raises(AgentInputError, match="empty"):
        agent.analyze("\n\t ", "email")


@pytest.mark.parametrize("value", [None, 42, [], {}])
def test_invalid_input_type(agent, value):
    with pytest.raises(AgentInputError, match="string"):
        agent.analyze(value, "sms")


def test_html_message(agent):
    result = agent.analyze("<b>Please verify</b> your account immediately.", "email")
    assert_structured(result)


def test_unknown_channel(agent):
    with pytest.raises(AgentInputError, match="channel"):
        agent.analyze("hello", "fax")


def test_sms_rejects_subject_by_ignoring_subject(agent):
    result = agent.analyze("see you tomorrow", "sms", subject="ignored subject")
    assert_structured(result)


def test_threshold_boundary_behavior(agent):
    assert agent.threshold == 0.1456
    assert abs(agent.threshold - 0.1456) == 0


def test_evidence_generation(agent):
    result = agent.analyze(
        "URGENT: verify your account now at http://192.168.1.10/login",
        "sms",
    )
    assert_structured(result)
    assert result["evidence"]["model"]
    assert result["evidence"]["context"]
    assert result["evidence"]["suspicious_phrases"]
    assert result["evidence"]["url"]
    assert result["evidence"]["url_warnings"]


def test_adapter_integration(agent):
    result = agent.analyze("Your parcel tracking notice is available.", "sms")
    assert result["model_information"]["model"] == "linear_svm"
    assert result["model_information"]["artifact"].endswith("linear_svm.joblib")


def test_repeated_inference_consistency(agent):
    message = "Please verify your account before the deadline."
    first = agent.analyze(message, "email")
    second = agent.analyze(message, "email")
    assert first == second


def test_model_loading_failure_is_explicit(tmp_path):
    from experimental_integration.linear_svm_candidate.inference.predictor import LinearSVMCandidate

    with pytest.raises(FileNotFoundError):
        LinearSVMCandidate(model_path=tmp_path / "missing.joblib")


def test_legitimate_model_result_calls_out_payment_pressure_disagreement():
    result = build_agent(0.08).analyze(
        "Please pay the processing fee with gift cards.",
        "email",
    )

    assert result["classification"] == "legitimate"
    assert any(
        item["category"] == "payment_pressure"
        for item in result["evidence"]["context"]
    )
    assert any("but separate heuristic indicators were detected" in warning for warning in result["warnings"])
    assert any("Do not treat this message as automatically safe" in warning for warning in result["warnings"])


def test_phishing_model_result_explains_absent_heuristic_indicators():
    result = build_agent(0.22).analyze("Team meeting starts at noon.", "email")

    assert result["classification"] == "phishing"
    assert not result["evidence"]["context"]
    assert not result["evidence"]["suspicious_phrases"]
    assert not result["evidence"]["url_warnings"]
    assert any("No context indicators" in warning for warning in result["warnings"])
    assert any("does not establish that the message is safe" in warning for warning in result["warnings"])


def test_suspicious_phrase_without_url_is_explicitly_distinguished():
    result = build_agent(0.22).analyze("Click here to review the agenda.", "email")

    assert result["evidence"]["suspicious_phrases"]
    assert result["evidence"]["extracted_urls"] == []
    assert any("No actual URL was detected" in warning for warning in result["warnings"])
    assert not any("HTTPS protects" in warning or "HTTP does not indicate" in warning for warning in result["warnings"])


@pytest.mark.parametrize(
    ("message", "scheme", "security_note"),
    [
        (
            "Visit http://example.test/notice",
            "http",
            "HTTP does not indicate transport encryption; this alone does not establish that the URL is malicious.",
        ),
        (
            "Visit https://example.test/notice",
            "https",
            "HTTPS protects the connection in transit but does not establish that the destination is trustworthy.",
        ),
    ],
)
def test_actual_http_and_https_urls_have_conditional_security_notes(
    message,
    scheme,
    security_note,
):
    result = build_agent(0.08).analyze(message, "email")

    assert len(result["evidence"]["extracted_urls"]) == 1
    assert result["evidence"]["extracted_urls"][0]["scheme"] == scheme
    assert any(security_note in warning for warning in result["warnings"])


def test_no_url_has_no_http_or_https_security_warning():
    result = build_agent(0.08).analyze("The meeting is at noon.", "email")

    assert result["evidence"]["extracted_urls"] == []
    assert any("No actual URL was detected" in warning for warning in result["warnings"])
    assert not any("HTTPS protects" in warning or "HTTP does not indicate" in warning for warning in result["warnings"])


@pytest.mark.parametrize(
    ("score", "classification", "near_threshold"),
    [
        (0.08, "legitimate", False),
        (0.1456, "phishing", True),
        (0.22, "phishing", False),
    ],
)
def test_score_explanation_and_threshold_behavior(score, classification, near_threshold):
    result = build_agent(score).analyze("A routine message.", "email")

    assert result["classification"] == classification
    assert result["threshold"] == 0.1456
    assert "calibrated model score" in result["explanation"]
    assert "not a guaranteed probability of phishing" in result["explanation"]
    assert "not the complete risk score for this message" in result["explanation"]
    assert any("near the classification threshold" in warning for warning in result["warnings"]) is near_threshold


def test_aggregate_metrics_keep_provenance_and_are_not_current_message_evidence():
    result = build_agent(0.22).analyze("A routine message.", "email")
    information = result["model_information"]

    assert information["test_metrics"] == {
        "f2": 0.9850,
        "recall": 0.9966,
        "precision": 0.9414,
        "false_negatives": 1,
    }
    assert information["selection_source"] == (
        "Stage 5 isolated Linear SVM candidate; selection rationale is unresolved. "
        "Stage 4E held-out test was not used for model selection."
    )
    assert "not evidence for this message" in information["test_metrics_note"]
    assert "not guaranteed email-only performance" in information["test_metrics_note"]


def test_real_model_label_score_and_frozen_threshold_are_unchanged(agent):
    message = "The lunch meeting has moved to Friday at noon."
    prediction = agent.adapter.analyse("sms", message)
    result = agent.analyze(message, "sms")

    assert agent.threshold == 0.1456
    assert result["threshold"] == prediction["threshold"] == 0.1456
    assert result["classification"] == prediction["label"]
    assert result["phishing_score"] == prediction["phishing_score"]


def test_inference_failure_propagates_without_fallback():
    class FailingAdapter:
        candidate = SimpleNamespace(threshold=0.1456)

        def analyse(self, channel, message, subject=None):
            del channel, message, subject
            raise RuntimeError("candidate inference failed")

    agent = IsolatedMessageAnalysisAgent(adapter=FailingAdapter())

    with pytest.raises(RuntimeError, match="candidate inference failed"):
        agent.analyze("A routine message.", "email")
