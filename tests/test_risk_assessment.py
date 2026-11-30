"""Tests for the deterministic risk rules.

Predictions are built by hand here, so these tests check the RULES only,
separately from the machine learning model.
"""

import pytest

from src.phishing_detector import Prediction
from src.context_analysis import ContextIndicator
from src.risk_assessment import CRITICAL, HIGH, LOW, MEDIUM, assess_risk
from src.suspicious_phrases import PhraseMatch
from src.url_analyzer import UrlReport

THRESHOLDS = {"classification_threshold": 0.5, "medium_threshold": 0.3, "high_threshold": 0.6}
RISK_SETTINGS = {"min_phrase_matches_to_raise": 2, "url_warning_raises_risk": True}

CLEAN_URL = UrlReport("https://example.com", "example.com", [])
BAD_URL = UrlReport("bit.ly/x", "bit.ly", ["Uses a URL shortener, which hides the real destination."])


def phrase(text, description="urgency or pressure to act quickly", category="test"):
    return PhraseMatch(phrase=text.lower(), category=category, description=description,
                       matched_text=text, spans=[(0, len(text))])


def prediction(score, threshold=0.5):
    label = "phishing" if score >= threshold else "legitimate"
    return Prediction(label=label, phishing_score=score, classification_threshold=threshold)


def assess(score, phrases=(), urls=(), thresholds=THRESHOLDS):
    return assess_risk(prediction(score, thresholds["classification_threshold"]),
                       list(phrases), list(urls), thresholds, RISK_SETTINGS,
                       context_indicators=[])


def test_low_score_no_indicators_is_low():
    risk = assess(0.1)
    assert risk.level == LOW and not risk.raised_by_indicators
    assert risk.situation == "legitimate"


def test_score_bands():
    assert assess(0.35).level == MEDIUM
    assert assess(0.55).level == MEDIUM
    assert assess(0.9).level == HIGH


def test_url_warning_raises_low_to_medium():
    risk = assess(0.1, urls=[BAD_URL])
    assert risk.model_level == LOW and risk.level == MEDIUM and risk.raised_by_indicators
    assert risk.situation == "uncertain"


def test_clean_url_does_not_raise_risk():
    assert assess(0.1, urls=[CLEAN_URL]).level == LOW


def test_one_phrase_is_not_enough_two_are():
    one = assess(0.1, phrases=[phrase("act now")])
    duplicate_family = assess(0.1, phrases=[phrase("act now"), phrase("immediate action")])
    assert one.level == LOW
    assert duplicate_family.score == one.score
    assert one.verdict == "Legitimate"


def test_combined_indicators_can_raise_risk_without_overriding_ml_verdict():
    risk = assess(0.4, phrases=[phrase("a"), phrase("b")], urls=[BAD_URL])
    assert risk.level == HIGH
    assert risk.verdict == "Suspicious"


def test_indicators_raise_phishing_medium_to_high():
    risk = assess(0.55, urls=[BAD_URL])
    assert risk.model_level == MEDIUM and risk.level == HIGH


def test_indicators_raise_at_most_one_level_and_never_lower():
    assert assess(0.9, urls=[BAD_URL]).level == HIGH
    assert assess(0.9).level == HIGH


@pytest.mark.parametrize("score", [0.5, 0.55, 0.65, 0.8, 0.99])
def test_phishing_prediction_is_never_low_even_with_odd_thresholds(score):
    odd = {"classification_threshold": 0.5, "medium_threshold": 0.85, "high_threshold": 0.95}
    risk = assess(score, thresholds=odd)
    assert risk.level != LOW
    assert risk.situation == "phishing"


@pytest.mark.parametrize("score", [0.0, 0.2, 0.3, 0.49, 0.5, 0.7, 1.0])
def test_level_is_always_valid(score):
    assert assess(score).level in {LOW, MEDIUM, HIGH, CRITICAL}


def test_explanation_reflects_actual_findings():
    risk = assess(0.9, phrases=[phrase("Verify your account", "requests for login details")], urls=[BAD_URL])
    assert "potentially phishing" in risk.explanation
    assert "0.9000" in risk.explanation
    assert "\"Verify your account\"" in risk.explanation
    assert "requests for login details" in risk.explanation
    assert "1 URL was detected" in risk.explanation


def test_explanation_without_indicators_does_not_promise_safety():
    risk = assess(0.1)
    assert "did not find enough evidence" in risk.explanation
    assert "does not guarantee" in risk.explanation
    assert "URL" not in risk.explanation.split("No suspicious")[0]  # no invented URL claims


def test_explanation_mentions_raised_risk():
    assert "raised from Low to Medium" in assess(0.1, urls=[BAD_URL]).explanation


def test_recommendations_match_situation():
    assert any("OTP" in r for r in assess(0.9).recommendations)
    assert any("caution" in r for r in assess(0.35).recommendations)
    assert any("can make mistakes" in r for r in assess(0.1).recommendations)


def test_extreme_scores_are_not_shown_as_certain():
    assert "above 0.9999" in assess(1.0).explanation
    assert "below 0.0001" in assess(0.0).explanation
    assert "1.0000" not in assess(0.99999).explanation
    assert "0.0000" not in assess(0.00004).explanation


def test_long_phrase_lists_are_shortened():
    many = [phrase(f"p{i}") for i in range(6)]
    assert "and 2 more" in assess(0.9, phrases=many).explanation


# ---------- regression tests for the threshold audit (2026-10-23) ----------
# These use the real stored thresholds from models/thresholds.json.
from decimal import Decimal  # noqa: E402

from src.risk_assessment import (  # noqa: E402
    REASON_BORDERLINE,
    REASON_INDICATORS,
    REASON_MEDIUM_BAND,
    format_score,
    format_threshold,
)

REAL = {"classification_threshold": 0.5, "medium_threshold": 0.2886, "high_threshold": 0.6006}
REAL_SETTINGS = {**RISK_SETTINGS, "borderline_margin": 0.05}


def assess_real(score, phrases=(), urls=()):
    return assess_risk(prediction(score, REAL["classification_threshold"]),
                       list(phrases), list(urls), REAL, REAL_SETTINGS)


@pytest.mark.parametrize("score, expected", [
    (0.49999, "0.4999"), (0.5, "0.5000"), (0.50001, "0.5000"),
    (0.28859, "0.2885"), (0.2886, "0.2886"),
    (0.60059, "0.6005"), (0.6006, "0.6006"),
    (0.123456, "0.1234"),
])
def test_score_shown_with_four_decimals_truncated(score, expected):
    assert format_score(score) == expected


def test_thresholds_shown_exactly():
    assert [format_threshold(REAL[k]) for k in ("classification_threshold", "medium_threshold",
                                                "high_threshold")] == ["0.5000", "0.2886", "0.6006"]


@pytest.mark.parametrize("score, label, level", [
    (0.28859, "legitimate", LOW),     # just below Medium
    (0.2886, "legitimate", MEDIUM),   # exactly Medium
    (0.49999, "legitimate", MEDIUM),  # just below phishing
    (0.5, "phishing", MEDIUM),        # exactly phishing
    (0.60059, "phishing", MEDIUM),    # just below High
    (0.6006, "phishing", HIGH),       # exactly High
])
def test_threshold_edges_and_display_agree(score, label, level):
    risk = assess_real(score)
    assert prediction(score).label == label
    assert risk.level == level
    # The DISPLAYED score must fall on the same side of each DISPLAYED threshold
    shown = Decimal(format_score(score))
    assert (shown >= Decimal(format_threshold(REAL["classification_threshold"]))) == (label == "phishing")
    assert (shown >= Decimal(format_threshold(REAL["medium_threshold"]))) == (level != LOW)
    assert (shown >= Decimal(format_threshold(REAL["high_threshold"]))) == (level == HIGH)


def test_medium_band_score_far_from_threshold_is_not_called_borderline():
    risk = assess_real(0.29)  # the audit's example
    assert risk.level == MEDIUM and risk.uncertainty_reason == REASON_MEDIUM_BAND
    assert "borderline" not in risk.explanation and "close to" not in risk.explanation
    assert "Medium-risk threshold (0.2886)" in risk.explanation
    assert "phishing threshold of 0.5000" in risk.explanation
    assert not any("borderline" in r for r in risk.recommendations)


@pytest.mark.parametrize("score", [0.45, 0.48, 0.49999])
def test_score_just_below_phishing_threshold_is_borderline(score):
    risk = assess_real(score)
    assert risk.uncertainty_reason == REASON_BORDERLINE
    assert "just below the phishing threshold (0.5000)" in risk.explanation


def test_borderline_margin_edge():
    assert assess_real(0.4499).uncertainty_reason == REASON_MEDIUM_BAND


def test_legitimate_raised_by_url_is_not_called_borderline():
    risk = assess_real(0.05, urls=[BAD_URL])
    assert risk.model_level == LOW and risk.level == MEDIUM
    assert risk.uncertainty_reason == REASON_INDICATORS
    assert "borderline" not in risk.explanation
    assert "did not find enough evidence" in risk.explanation
    assert "raised from Low to Medium" in risk.explanation


def test_legitimate_raised_by_phrases_is_not_called_borderline():
    risk = assess_real(0.05, phrases=[
        phrase("act now", category="urgency"),
        phrase("click here", category="call_to_action"),
    ])
    assert risk.level == LOW
    assert risk.uncertainty_reason is None
    assert "borderline" not in risk.explanation


def test_no_uncertainty_reason_for_phishing_or_low():
    assert assess_real(0.9).uncertainty_reason is None
    assert assess_real(0.55).uncertainty_reason is None
    assert assess_real(0.1).uncertainty_reason is None


def test_missing_borderline_margin_setting_uses_default():
    risk = assess_risk(prediction(0.48), [], [], REAL, RISK_SETTINGS)  # no borderline_margin key
    assert risk.uncertainty_reason == REASON_BORDERLINE


def test_clearly_legitimate_message_stays_low():
    risk = assess_risk(prediction(0.05), [], [], REAL, REAL_SETTINGS, [])
    assert risk.score < 20
    assert risk.level == LOW
    assert risk.verdict == "Legitimate"


def test_high_risk_phishing_combines_model_context_and_url_evidence():
    context = [
        ContextIndicator("sensitive_information_request", "credential request",
                         "send your OTP", 0, 13),
        ContextIndicator("payment_pressure", "payment request", "pay now", 14, 21),
        ContextIndicator("urgency", "time pressure", "act now", 22, 29),
    ]
    report = UrlReport("http://192.168.1.1/login", "192.168.1.1",
                       ["Uses an IP address instead of a domain name."])
    risk = assess_risk(prediction(0.95), [phrase("share your otp", category="credentials")],
                       [report], REAL, REAL_SETTINGS, context)

    assert risk.level == CRITICAL
    assert risk.verdict == "Phishing"
    assert any("OTP" in recommendation for recommendation in risk.recommendations)
    assert risk.score == sum(item.points for item in risk.evidence)


def test_distinct_indicators_add_evidence_but_single_keyword_does_not_prove_phishing():
    prediction_low = prediction(0.05)
    urgency = ContextIndicator("urgency", "time pressure language", "Act now", 0, 7)
    threat = ContextIndicator("account_threat", "account access threat",
                              "account will be blocked", 8, 32)
    single = assess_risk(prediction_low, [], [], REAL, REAL_SETTINGS, [urgency])
    combined = assess_risk(prediction_low, [], [], REAL, REAL_SETTINGS, [urgency, threat])

    assert single.level == LOW
    assert single.verdict == "Legitimate"
    assert combined.score > single.score
    assert combined.verdict == "Suspicious"


def test_legitimate_otp_and_verification_language_is_not_called_phishing():
    message = (
        "Your bank verification code is 482913. Never share it. "
        "Review the verification request in your bank app."
    )
    from src.context_analysis import analyse_context
    from src.suspicious_phrases import find_suspicious_phrases

    risk = assess_risk(
        prediction(0.05),
        find_suspicious_phrases(message),
        [],
        REAL,
        REAL_SETTINGS,
        analyse_context(message),
    )

    assert risk.verdict != "Phishing"
    assert risk.level in {LOW, MEDIUM}


def test_suspicious_url_adds_risk_but_no_url_is_safe_to_handle():
    suspicious_url = UrlReport(
        "http://192.168.1.2/login",
        "192.168.1.2",
        ["Uses an IP address instead of a domain name."],
    )
    with_url = assess_risk(prediction(0.05), [], [suspicious_url], REAL, REAL_SETTINGS, [])
    without_url = assess_risk(prediction(0.05), [], [], REAL, REAL_SETTINGS, [])

    assert with_url.score > without_url.score
    assert with_url.level == MEDIUM
    assert without_url.level == LOW
    assert not any(item.source == "url" for item in without_url.evidence)


def test_http_alone_is_not_risk_evidence_and_https_is_not_legitimacy_evidence():
    http = UrlReport("http://example.com", "example.com", [])
    https = UrlReport("https://example.com", "example.com", [])
    http_risk = assess_risk(prediction(0.05), [], [http], REAL, REAL_SETTINGS, [])
    https_risk = assess_risk(prediction(0.05), [], [https], REAL, REAL_SETTINGS, [])

    assert http_risk.score == https_risk.score
    assert http_risk.level == https_risk.level == LOW
    assert not any(item.source == "url" for item in http_risk.evidence + https_risk.evidence)


def test_inconclusive_prediction_adds_uncertainty_and_keeps_distinct_verdict():
    uncertain = Prediction("legitimate", 0.49, 0.5, uncertainty_margin=0.05)
    risk = assess_risk(uncertain, [], [], REAL, REAL_SETTINGS, [])

    assert risk.verdict == "Inconclusive"
    assert risk.level == MEDIUM
    assert any(item.source == "classification_uncertainty" for item in risk.evidence)


def test_overlapping_context_and_phrase_evidence_is_counted_once():
    context = ContextIndicator("urgency", "time pressure language", "Act now", 0, 7)
    match = phrase("Act now", category="urgency")
    separate = assess_risk(prediction(0.05), [match], [], REAL, REAL_SETTINGS, [])
    overlapping = assess_risk(prediction(0.05), [match], [], REAL, REAL_SETTINGS, [context])

    assert overlapping.score == separate.score
    assert len([item for item in overlapping.evidence if item.source in {"context", "phrase"}]) == 1


def test_missing_evidence_is_reported_as_unavailable_without_points():
    risk = assess_risk(prediction(0.05), None, None, REAL, REAL_SETTINGS, None)

    assert risk.level == LOW
    assert risk.verdict == "Inconclusive"
    assert any("inconclusive" in item.lower() for item in risk.recommendations)
    assert risk.unavailable_evidence == ["context", "phrase", "URL"]
    assert "unavailable" in risk.explanation
    assert "No suspicious phrases or URL warnings were detected" not in risk.explanation
