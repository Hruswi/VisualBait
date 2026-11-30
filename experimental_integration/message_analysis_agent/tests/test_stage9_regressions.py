import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.sparse import csr_matrix


PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from experimental_integration.linear_svm_candidate.inference.predictor import (
    FROZEN_THRESHOLD,
    LinearSVMCandidate,
)
from experimental_integration.message_analysis_agent.agent import (
    AgentInputError,
    IsolatedMessageAnalysisAgent,
)
from experimental_integration.message_analysis_agent.evidence import (
    collect_heuristic_evidence,
)


class StubAdapter:
    def __init__(self, score=0.08, threshold=FROZEN_THRESHOLD):
        self.candidate = SimpleNamespace(threshold=threshold)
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
            "supporting_terms": (),
            "opposing_terms": (),
        }


def _candidate_with_feature_weights(names, weights):
    class Vectorizer:
        def transform(self, texts):
            assert texts == ["sample"]
            return csr_matrix(np.ones((1, len(names))))

        def get_feature_names_out(self):
            return np.asarray(names)

    classifier = SimpleNamespace(
        calibrated_classifiers_=[
            SimpleNamespace(estimator=SimpleNamespace(coef_=np.asarray([weights])))
        ]
    )
    candidate = object.__new__(LinearSVMCandidate)
    candidate.pipeline = SimpleNamespace(
        named_steps={
            "tfidf": Vectorizer(),
            "classifier": classifier,
        }
    )
    return candidate


@pytest.mark.parametrize(
    ("names", "weights", "expected_supporting", "expected_opposing"),
    [
        (["strong", "weak"], [3.0, 1.0], ("strong", "weak"), ()),
        (["weak", "strong"], [-1.0, -4.0], (), ("strong", "weak")),
        (
            ["zero", "zeta", "alpha", "worse", "bad"],
            [0.0, 2.0, 2.0, -3.0, -1.0],
            ("alpha", "zeta"),
            ("worse", "bad"),
        ),
    ],
)
def test_weighted_terms_are_directional_and_ties_are_stable(
    names,
    weights,
    expected_supporting,
    expected_opposing,
):
    candidate = _candidate_with_feature_weights(names, weights)

    supporting, opposing = candidate._supporting_terms("sample")

    assert supporting == expected_supporting
    assert opposing == expected_opposing


def test_candidate_rejects_non_frozen_threshold_override():
    with pytest.raises(ValueError, match="frozen at 0.1456"):
        LinearSVMCandidate(threshold=0.2)


def test_candidate_threshold_cannot_be_mutated():
    from experimental_integration.linear_svm_candidate.inference.predictor import (
        DEFAULT_MODEL_PATH,
    )

    model = LinearSVMCandidate(model_path=DEFAULT_MODEL_PATH)
    with pytest.raises(AttributeError):
        model.threshold = 0.2
    assert model.threshold == FROZEN_THRESHOLD


def test_agent_rejects_injected_non_frozen_threshold():
    with pytest.raises(ValueError, match="requires the frozen 0.1456"):
        IsolatedMessageAnalysisAgent(adapter=StubAdapter(threshold=0.2))


def test_agent_rejects_prediction_with_non_frozen_threshold():
    class MismatchedAdapter(StubAdapter):
        def analyse(self, channel, message, subject=None):
            prediction = super().analyse(channel, message, subject)
            prediction["threshold"] = 0.2
            return prediction

    agent = IsolatedMessageAnalysisAgent(adapter=MismatchedAdapter())
    with pytest.raises(RuntimeError, match="did not use the frozen threshold"):
        agent.analyze("A routine update.", channel="email")


def test_subject_only_email_is_accepted():
    adapter = StubAdapter()
    agent = IsolatedMessageAnalysisAgent(adapter=adapter)

    result = agent.analyze("", channel="email", subject="Account security notice")

    assert result["status"] == "analyzed"
    assert adapter.last_request == ("email", "", "Account security notice")


def test_subject_only_email_works_with_real_candidate():
    result = IsolatedMessageAnalysisAgent().analyze(
        "",
        channel="email",
        subject="Account security notice",
    )

    assert result["status"] == "analyzed"
    assert result["threshold"] == FROZEN_THRESHOLD


def test_subject_allows_email_whitespace_body():
    result = IsolatedMessageAnalysisAgent(adapter=StubAdapter()).analyze(
        " \t ",
        channel="email",
        subject="Meeting agenda",
    )

    assert result["status"] == "analyzed"


def test_combined_email_subject_and_body_limit_is_enforced():
    message = "a" * 20000

    with pytest.raises(AgentInputError, match="combined email exceeds 20000"):
        IsolatedMessageAnalysisAgent(adapter=StubAdapter()).analyze(
            message,
            channel="email",
            subject="x",
        )


def test_empty_sms_remains_invalid_even_with_subject():
    with pytest.raises(AgentInputError, match="empty"):
        IsolatedMessageAnalysisAgent(adapter=StubAdapter()).analyze(
            "",
            channel="sms",
            subject="Ignored",
        )


def test_html_hidden_content_is_excluded_but_href_url_is_retained():
    message = (
        "<script>urgent verify your account now</script>"
        "<style>account suspended immediately</style>"
        "<a href='https://example.test/notice'>Routine notice</a>"
    )
    adapter = StubAdapter()
    agent = IsolatedMessageAnalysisAgent(adapter=adapter)

    result = agent.analyze(message, channel="email")

    assert not result["evidence"]["context"]
    assert not result["evidence"]["suspicious_phrases"]
    assert result["evidence"]["extracted_urls"][0]["url"] == (
        "https://example.test/notice"
    )
    assert "urgent verify your account" not in adapter.last_request[1]
    assert "account suspended immediately" not in adapter.last_request[1]


def test_malformed_html_is_processed_without_crashing():
    result = IsolatedMessageAnalysisAgent(adapter=StubAdapter()).analyze(
        "<div>Routine project update",
        channel="email",
    )

    assert result["status"] == "analyzed"


def test_unclosed_script_content_is_rejected_as_empty_visible_input():
    agent = IsolatedMessageAnalysisAgent(adapter=StubAdapter())

    with pytest.raises(AgentInputError, match="empty after HTML"):
        agent.analyze("<script>urgent verify your account", channel="email")


def test_heuristic_evidence_uses_visible_text_and_original_offsets():
    message = "<b>Urgent</b>: verify your account now."

    evidence = collect_heuristic_evidence(message)

    assert evidence["suspicious_phrases"]
    match = evidence["suspicious_phrases"][0]["matched_text"]
    assert "verify" in match.lower()
