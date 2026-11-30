import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from experimental_integration.linear_svm_candidate.inference.adapter import LinearSVMCandidateAdapter
from experimental_integration.linear_svm_candidate.inference.predictor import LinearSVMCandidate
from experimental_integration.linear_svm_candidate.preprocessing.preprocessor import clean_for_inference
from src.preprocessing import clean_text


@pytest.fixture(scope="module")
def candidate():
    model_path = PROJECT_ROOT / "models" / "experiments" / "stage4d_20261129" / "linear_svm.joblib"
    return LinearSVMCandidate(model_path=model_path)


def test_selected_model_loads_and_uses_frozen_threshold(candidate):
    assert candidate.threshold == 0.1456
    assert candidate.pipeline.classes_.tolist() == [0, 1]
    assert candidate.pipeline.named_steps["tfidf"].vocabulary_


@pytest.mark.parametrize("message", [
    "Your parcel is ready. Open the tracking link from the delivery notice.",
    "Please verify your account immediately or it will be suspended.",
    "Your bank account has unusual activity; reset your password now.",
])
def test_phishing_style_unseen_messages_produce_valid_predictions(candidate, message):
    result = candidate.predict(message)
    assert result.label in ("legitimate", "phishing")
    assert 0.0 <= result.phishing_score <= 1.0
    assert result.threshold == 0.1456


@pytest.mark.parametrize("message", [
    "Hi team, the project meeting has moved to Thursday at 2 pm.",
    "Thanks for sending the report. I reviewed it and left no requested changes.",
    "The grocery order will arrive tomorrow afternoon.",
])
def test_legitimate_style_unseen_messages_produce_valid_predictions(candidate, message):
    result = candidate.predict(message)
    assert result.label in ("legitimate", "phishing")
    assert 0.0 <= result.phishing_score <= 1.0


@pytest.mark.parametrize("message", ["", "   ", "\n\t"])
def test_empty_messages_are_rejected(candidate, message):
    with pytest.raises(ValueError, match="empty"):
        candidate.predict(message)


def test_invalid_input_is_rejected(candidate):
    with pytest.raises(ValueError, match="string"):
        candidate.predict(None)


def test_unseen_html_format_is_preprocessed_consistently(candidate):
    message = "<p>Verify <b>your</b> account now.</p>"
    result = candidate.predict(message)
    assert candidate.threshold == 0.1456
    assert clean_for_inference(message) == clean_text(message)
    assert 0.0 <= result.phishing_score <= 1.0


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (0.1455, "legitimate"),
        (0.1456, "phishing"),
        (0.1457, "phishing"),
    ],
)
def test_threshold_boundary(candidate, score, expected):
    assert candidate.threshold_label(score, candidate.threshold) == expected


def test_preprocessing_consistency_is_pipeline_embedding(candidate):
    message = "  <b>VERIFY</b>  your account at https://example.com/login  "
    cleaned = clean_text(message)
    direct = candidate.pipeline.predict([cleaned])[0]
    candidate_score = candidate.pipeline.predict_proba([cleaned])[0, 1]
    assert direct in (0, 1)
    assert 0.0 <= candidate_score <= 1.0


def test_future_adapter_is_separate_from_production():
    adapter = LinearSVMCandidateAdapter()
    email_result = adapter.analyse("email", "Hello, the meeting agenda is attached.")
    sms_result = adapter.analyse("sms", "Hello, are we still meeting at 2?")
    assert email_result["classifier"] == "linear_svm"
    assert sms_result["classifier"] == "linear_svm"


def test_adapter_rejects_unknown_channel():
    adapter = LinearSVMCandidateAdapter()
    with pytest.raises(ValueError, match="channel"):
        adapter.analyse("push", "hello")
