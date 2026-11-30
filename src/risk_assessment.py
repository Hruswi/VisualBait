"""Combine model and rule-based findings into an explainable risk assessment.

The overall risk score is an additive evidence score from 0 to 100; it is not
the model score or a probability. The model score contributes:

  * 0-19 below the Medium threshold
  * 20-29 from the Medium threshold to the classification threshold
  * 30-39 from the classification threshold to the High threshold
  * 40-42 from the High threshold upward

Scores within the model's uncertainty margin add 4 points and cannot produce
a Low risk. Detected context/phrase evidence contributes once per evidence
family (maximum 30 points); URL evidence contributes once per unique URL and
is capped at 20 points. Context and phrases describing the same behavior share
one family, and overlapping findings never score twice. Evidence points are
capped at 50 overall. Risk levels are Low (0-19), Medium (20-39), High (40-64)
and Critical (65-100).

The model score remains an uncalibrated classifier score, not a probability.
HTTPS contributes no positive evidence, and HTTP alone contributes no
negative evidence. A lone low-severity phrase is never enough to call a
message phishing. Missing evidence sources contribute no points and are
identified as unavailable rather than described as clean. A Low result with
an unavailable evidence source has an Inconclusive verdict.
"""

from dataclasses import dataclass, field
from decimal import ROUND_DOWN, Decimal

from src.config import load_settings
from src.context_analysis import ContextIndicator
from src.phishing_detector import Prediction
from src.suspicious_phrases import PhraseMatch
from src.url_analyzer import UrlReport

LOW, MEDIUM, HIGH, CRITICAL = "Low", "Medium", "High", "Critical"

VERDICT_PHISHING = "Phishing"
VERDICT_LEGITIMATE = "Legitimate"
VERDICT_SUSPICIOUS = "Suspicious"
VERDICT_INCONCLUSIVE = "Inconclusive"

# Keep the legacy situation values stable for API consumers.
SITUATION_PHISHING = "phishing"
SITUATION_UNCERTAIN = "uncertain"
SITUATION_LEGITIMATE = "legitimate"
SITUATION_SUSPICIOUS = "suspicious"
SITUATION_INCONCLUSIVE = "inconclusive"

REASON_BORDERLINE = "borderline_score"
REASON_MEDIUM_BAND = "medium_band_score"
REASON_INDICATORS = "raised_by_indicators"

DEFAULT_BORDERLINE_MARGIN = 0.05
UNCERTAINTY_POINTS = 4
MAX_CONTEXT_POINTS = 30
MAX_URL_POINTS = 20
MAX_EVIDENCE_POINTS = 50

_CONTEXT_FAMILY_POINTS = {
    "credential_request": 24,
    "payment_pressure": 20,
    "account_threat": 18,
    "emotional_pressure": 18,
    "authority_action": 15,
    "account_action": 12,
    "reward_bait": 12,
    "call_to_action": 8,
    "urgency": 6,
    "suspicious_language": 5,
}

_CONTEXT_CATEGORY_FAMILY = {
    "sensitive_information_request": "credential_request",
    "account_verification_request": "account_action",
    "account_threat": "account_threat",
    "payment_pressure": "payment_pressure",
    "emotional_pressure": "emotional_pressure",
    "authority_action": "authority_action",
    "reward_bait": "reward_bait",
    "urgency": "urgency",
}

_PHRASE_CATEGORY_FAMILY = {
    "urgency": "urgency",
    "account_threat": "account_threat",
    "rewards": "reward_bait",
    "payment": "payment_pressure",
    "call_to_action": "call_to_action",
}

_URL_WARNING_POINTS = {
    "userinfo_destination_trick": 24,
    "ip_address_host": 20,
    "numeric_ip_host": 20,
    "mixed_script_hostname": 20,
    "lookalike_domain": 18,
    "external_redirect_parameter": 18,
    "encoded_hostname": 16,
    "backslash_obfuscation": 16,
    "double_encoded_delimiter": 16,
    "url_shortener": 16,
    "suspicious_path": 16,
    "misleading_domain_structure": 12,
    "excessive_subdomains": 10,
    "sensitive_query_parameter": 8,
    "long_url": 8,
    "official_sounding_hostname": 5,
    "encoded_scheme": 12,
    "encoded_delimiter": 8,
    "invalid_percent_encoding": 12,
    "malformed_url": 12,
    "url_inspection_limit": 8,
}

RECOMMENDATIONS = {
    SITUATION_PHISHING: [
        "Do not click links or call numbers in this message.",
        "Never share passwords, PINs or one-time passwords (OTPs).",
        "Verify the request using official contact details you find yourself, not those in the message.",
        "Do not open unexpected attachments.",
        "Report the message to the organisation it claims to come from, then delete it.",
    ],
    SITUATION_SUSPICIOUS: [
        "Treat this message with caution; do not act on its links or contact details.",
        "Verify the sender and request through an official channel you find independently.",
        "Do not share passwords, PINs or one-time passwords (OTPs) in response to a message.",
    ],
    SITUATION_UNCERTAIN: [
        "Treat this message with caution until you have verified it.",
        "Verify the sender and the request through an official channel before acting.",
        "Avoid clicking links or sharing personal details until you have verified it.",
    ],
    SITUATION_INCONCLUSIVE: [
        "The model result is inconclusive; do not treat it as proof of safety or phishing.",
        "Verify the sender and request through an official channel you find independently.",
        "Avoid links, payments and sharing credentials until you have verified the request.",
    ],
    SITUATION_LEGITIMATE: [
        "The model and available checks did not find enough evidence of phishing.",
        "Automated detection can make mistakes. If the message asks for money, "
        "passwords or OTPs, verify it independently first.",
    ],
}


@dataclass(frozen=True)
class RiskEvidence:
    source: str
    category: str
    description: str
    evidence: str
    points: int


@dataclass
class RiskAssessment:
    level: str
    model_level: str
    raised_by_indicators: bool
    situation: str
    explanation: str
    recommendations: list[str]
    uncertainty_reason: str | None = None
    score: int = 0
    verdict: str = VERDICT_LEGITIMATE
    evidence: list[RiskEvidence] = field(default_factory=list)
    unavailable_evidence: list[str] = field(default_factory=list)


def model_risk_level(prediction: Prediction, thresholds: dict) -> str:
    score = prediction.phishing_score
    if score >= thresholds["high_threshold"]:
        level = HIGH
    elif score >= thresholds["medium_threshold"]:
        level = MEDIUM
    else:
        level = LOW
    if prediction.is_phishing and level == LOW:
        level = MEDIUM
    return level


def _level_for_score(score: int) -> str:
    if score >= 65:
        return CRITICAL
    if score >= 40:
        return HIGH
    if score >= 20:
        return MEDIUM
    return LOW


def _interpolate(value: float, start: float, end: float, low: int, high: int) -> int:
    if end <= start:
        return high if value >= end else low
    fraction = min(1.0, max(0.0, (value - start) / (end - start)))
    return low + round(fraction * (high - low))


def _model_score_points(prediction: Prediction, thresholds: dict) -> int:
    score = min(1.0, max(0.0, prediction.phishing_score))
    medium = thresholds.get("medium_threshold", 0.3)
    classification = thresholds.get("classification_threshold", 0.5)
    high = thresholds.get("high_threshold", 0.8)
    if score >= high:
        points = _interpolate(score, high, 1.0, 40, 42)
    elif score >= classification:
        points = _interpolate(score, classification, high, 30, 39)
    elif score >= medium:
        points = _interpolate(score, medium, classification, 20, 29)
    elif medium > 0:
        points = min(19, round(19 * score / medium))
    else:
        points = 19 if score > 0 else 0
    if prediction.is_phishing:
        points = max(points, 20)
    return points


def indicators_present(phrase_matches: list[PhraseMatch], url_reports: list[UrlReport],
                       risk_settings: dict) -> bool:
    """Compatibility helper: test whether legacy phrase/URL indicators exist."""
    warned_url = any(report.has_warnings for report in (url_reports or []))
    phrase_families = {
        _phrase_family(match) for match in (phrase_matches or [])
    }
    return warned_url or len(phrase_families) >= risk_settings.get("min_phrase_matches_to_raise", 2)


def _phrase_family(match: PhraseMatch) -> str:
    category = match.category.casefold()
    if category == "credentials":
        text = match.matched_text.casefold()
        credential_terms = ("otp", "password", "passcode", "pin", "verification code",
                            "security code", "cvv", "bank details")
        return "credential_request" if any(term in text for term in credential_terms) else "account_action"
    return _PHRASE_CATEGORY_FAMILY.get(category, "suspicious_language")


def _join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def format_score(score: float) -> str:
    """Truncate the model score for display so it never rounds across a threshold."""
    shown = Decimal(repr(float(score))).quantize(Decimal("0.0001"), rounding=ROUND_DOWN)
    if shown >= 1:
        return "above 0.9999"
    if shown <= 0:
        return "below 0.0001"
    return f"{shown:.4f}"


def format_threshold(value: float) -> str:
    return f"{value:.4f}"


def legitimate_uncertainty_reason(prediction: Prediction, model_level: str, final_level: str,
                                  borderline_margin: float) -> str | None:
    if prediction.is_phishing or final_level != MEDIUM:
        return None
    if model_level == LOW:
        return REASON_INDICATORS
    distance = prediction.classification_threshold - prediction.phishing_score
    return REASON_BORDERLINE if distance <= borderline_margin else REASON_MEDIUM_BAND


def _context_evidence(phrase_matches: list[PhraseMatch],
                      context_indicators: list[ContextIndicator]) -> list[RiskEvidence]:
    candidates: dict[str, RiskEvidence] = {}
    for indicator in context_indicators:
        family = _CONTEXT_CATEGORY_FAMILY.get(indicator.category, "suspicious_language")
        candidate = RiskEvidence(
            source="context",
            category=indicator.category,
            description=indicator.description,
            evidence=indicator.matched_text,
            points=_CONTEXT_FAMILY_POINTS[family],
        )
        if family not in candidates or candidate.points > candidates[family].points:
            candidates[family] = candidate

    for match in phrase_matches:
        family = _phrase_family(match)
        candidate = RiskEvidence(
            source="phrase",
            category=match.category,
            description=match.description,
            evidence=match.matched_text,
            points=_CONTEXT_FAMILY_POINTS[family],
        )
        if family not in candidates or candidate.points > candidates[family].points:
            candidates[family] = candidate
    return sorted(candidates.values(), key=lambda item: (-item.points, item.category))


def _model_evidence(prediction: Prediction, points: int, thresholds: dict) -> RiskEvidence:
    score = prediction.phishing_score
    if score >= thresholds.get("high_threshold", 0.8):
        band = "High-risk score band"
    elif score >= thresholds.get("classification_threshold", 0.5):
        band = "classification-to-High score band"
    elif score >= thresholds.get("medium_threshold", 0.3):
        band = "Medium-to-classification score band"
    else:
        band = "below-Medium score band"
    return RiskEvidence(
        source="machine_learning",
        category="model_score_band",
        description=band,
        evidence=f"model score {format_score(score)}",
        points=points,
    )


def _url_evidence(url_reports: list[UrlReport]) -> list[RiskEvidence]:
    by_url: dict[str, RiskEvidence] = {}
    for report in url_reports:
        if not report.has_warnings:
            continue
        if report.warning_details:
            warning = max(
                report.warning_details,
                key=lambda item: _URL_WARNING_POINTS.get(item.code, 15),
            )
            points = _URL_WARNING_POINTS.get(warning.code, 15)
            category = warning.code
            description = warning.description
            evidence = warning.evidence or report.url
        else:
            points = 18
            category = "url_warning"
            description = report.warnings[0] if report.warnings else "URL structural warning"
            evidence = report.url
        candidate = RiskEvidence(
            source="url",
            category=category,
            description=description,
            evidence=evidence,
            points=points,
        )
        previous = by_url.get(report.url)
        if previous is None or candidate.points > previous.points:
            by_url[report.url] = candidate
    return sorted(by_url.values(), key=lambda item: (-item.points, item.evidence))


def _apply_cap(candidates: list[RiskEvidence], cap: int) -> list[RiskEvidence]:
    contributions = []
    remaining = cap
    for candidate in candidates:
        if remaining <= 0:
            break
        points = min(candidate.points, remaining)
        contributions.append(RiskEvidence(
            source=candidate.source,
            category=candidate.category,
            description=candidate.description,
            evidence=candidate.evidence,
            points=points,
        ))
        remaining -= points
    return contributions


def _canonical_verdict(prediction: Prediction, level: str,
                      unavailable_evidence: list[str]) -> str:
    if prediction.is_uncertain:
        return VERDICT_INCONCLUSIVE
    if prediction.is_phishing:
        return VERDICT_PHISHING
    if level != LOW:
        return VERDICT_SUSPICIOUS
    if unavailable_evidence:
        return VERDICT_INCONCLUSIVE
    return VERDICT_LEGITIMATE


def build_explanation(prediction: Prediction, model_level: str, final_level: str,
                      phrase_matches: list[PhraseMatch], url_reports: list[UrlReport],
                      thresholds: dict, uncertainty_reason: str | None = None,
                      max_quoted_phrases: int = 4,
                      context_indicators: list[ContextIndicator] | None = None,
                      score: int | None = None,
                      evidence: list[RiskEvidence] | None = None,
                      unavailable_evidence: list[str] | None = None) -> str:
    """Explain only the findings supplied by the analysis pipeline."""
    shown_score = format_score(prediction.phishing_score)
    cutoff = format_threshold(prediction.classification_threshold)
    if prediction.is_uncertain:
        if uncertainty_reason == REASON_BORDERLINE:
            sentences = [
                f"The model classified this message as legitimate, but its score ({shown_score}) is just "
                f"below the phishing threshold ({cutoff}), so the result is borderline and inconclusive."
            ]
        else:
            sentences = [
                f"The model score ({shown_score}) is within its configured uncertainty margin "
                f"of the classification threshold ({cutoff}), so its result is inconclusive."
            ]
    elif prediction.is_phishing:
        sentences = [f"The model classified this message as potentially phishing "
                     f"(model score {shown_score})."]
    elif uncertainty_reason == REASON_BORDERLINE:
        sentences = [f"The model classified this message as legitimate, but its score ({shown_score}) "
                     f"is just below the phishing threshold ({cutoff}), so the result is borderline."]
    elif model_level == MEDIUM:
        sentences = [f"The model classified this message as legitimate (model score {shown_score}, "
                     f"below the phishing threshold of {cutoff}). The score is above the Medium-risk "
                     f"threshold ({format_threshold(thresholds.get('medium_threshold', 0.3))}), "
                     "so the message deserves caution even though it is not classified as phishing."]
    else:
        sentences = [f"The model did not find enough evidence of phishing (model score {shown_score})."]

    unique_phrases = list(dict.fromkeys(
        (match.description, match.matched_text) for match in phrase_matches
    ))
    if unique_phrases:
        descriptions = list(dict.fromkeys(description for description, _ in unique_phrases))
        quoted = ", ".join(f"\"{text}\"" for _, text in unique_phrases[:max_quoted_phrases])
        if len(unique_phrases) > max_quoted_phrases:
            quoted += f" and {len(unique_phrases) - max_quoted_phrases} more"
        sentences.append(f"It contains language associated with {_join(descriptions)}: {quoted}.")

    if context_indicators:
        findings = list(dict.fromkeys(
            (indicator.description, indicator.matched_text) for indicator in context_indicators
        ))
        details = "; ".join(
            f"{description}: \"{text}\"" for description, text in findings[:4]
        )
        if len(findings) > 4:
            details += f"; and {len(findings) - 4} more"
        sentences.append(f"Context analysis detected {details}.")

    if url_reports:
        flagged = sum(report.has_warnings for report in url_reports)
        url_word = "URL was" if len(url_reports) == 1 else "URLs were"
        if flagged:
            warnings = list(dict.fromkeys(
                f"{warning.description} (evidence: {warning.evidence})"
                for report in url_reports for warning in report.warning_details
            ))
            warning_text = f" Findings included {_join(warnings[:3])}." if warnings else ""
            sentences.append(f"{len(url_reports)} {url_word} detected, and {flagged} "
                             f"showed structural warning signs.{warning_text}")
        else:
            sentences.append(f"{len(url_reports)} {url_word} detected with no structural warnings.")

    if score is not None:
        sentences.append(
            f"The combined risk score is {score}/100 ({final_level}); it is separate from the model score."
        )
    if evidence:
        points = ", ".join(
            f"{item.source} {item.category} +{item.points}" for item in evidence
        )
        sentences.append(f"Scored evidence: {points}.")
    if unavailable_evidence:
        sentences.append(
            "Evidence sources unavailable: " + _join(unavailable_evidence) + "; no points were added for them."
        )
    unavailable_sources = set(unavailable_evidence or [])
    if (
        not phrase_matches
        and not any(report.has_warnings for report in url_reports)
        and not {"phrase", "URL"}.intersection(unavailable_sources)
    ):
        sentences.append("No suspicious phrases or URL warnings were detected by the available checks. "
                         "This does not guarantee that the message is safe.")

    if model_level != final_level and score is not None:
        sentences.append(f"The risk was raised from {model_level} to {final_level} by scored evidence.")
    return " ".join(sentences)


def assess_risk(prediction: Prediction, phrase_matches: list[PhraseMatch] | None,
                url_reports: list[UrlReport] | None, thresholds: dict,
                risk_settings: dict | None = None,
                context_indicators: list[ContextIndicator] | None = None) -> RiskAssessment:
    """Score the ML output and any available contextual, phrase and URL evidence."""
    risk_settings = load_settings()["risk"] if risk_settings is None else risk_settings
    unavailable = [
        name for name, value in (
            ("context", context_indicators),
            ("phrase", phrase_matches),
            ("URL", url_reports),
        ) if value is None
    ]
    phrases = phrase_matches or []
    urls = url_reports or []
    contexts = context_indicators or []

    model_level = model_risk_level(prediction, thresholds)
    model_points = _model_score_points(prediction, thresholds)
    context_contributions = _apply_cap(_context_evidence(phrases, contexts), MAX_CONTEXT_POINTS)
    url_contributions = _apply_cap(_url_evidence(urls), MAX_URL_POINTS)
    evidence = [_model_evidence(prediction, model_points, thresholds)]
    if prediction.is_uncertain:
        evidence.append(RiskEvidence(
            source="classification_uncertainty",
            category="near_threshold_score",
            description="Score lies within the configured classification-uncertainty margin.",
            evidence=f"model score {format_score(prediction.phishing_score)}; "
                     f"threshold {format_threshold(prediction.classification_threshold)}",
            points=UNCERTAINTY_POINTS,
        ))
    evidence.extend(context_contributions + url_contributions)
    evidence_points = min(
        MAX_EVIDENCE_POINTS,
        sum(item.points for item in context_contributions + url_contributions),
    )
    uncertainty_points = UNCERTAINTY_POINTS if prediction.is_uncertain else 0
    score = min(100, model_points + uncertainty_points + evidence_points)
    if prediction.is_uncertain:
        score = max(score, 20)
    final_level = _level_for_score(score)

    if prediction.is_phishing:
        situation = SITUATION_PHISHING
    elif final_level == LOW:
        situation = SITUATION_LEGITIMATE
    else:
        situation = SITUATION_UNCERTAIN

    verdict = _canonical_verdict(prediction, final_level, unavailable)
    reason = legitimate_uncertainty_reason(
        prediction,
        model_level,
        final_level,
        risk_settings.get("borderline_margin", DEFAULT_BORDERLINE_MARGIN),
    )
    raised_by_indicators = (
        evidence_points > 0
        and ({"Low": 0, "Medium": 1, "High": 2, "Critical": 3}[final_level]
             > {"Low": 0, "Medium": 1, "High": 2, "Critical": 3}[model_level])
    )
    explanation = build_explanation(
        prediction,
        model_level,
        final_level,
        phrases,
        urls,
        thresholds,
        reason,
        context_indicators=contexts,
        score=score,
        evidence=evidence,
        unavailable_evidence=unavailable,
    )
    recommendation_situation = {
        VERDICT_PHISHING: SITUATION_PHISHING,
        VERDICT_SUSPICIOUS: SITUATION_SUSPICIOUS,
        VERDICT_INCONCLUSIVE: SITUATION_INCONCLUSIVE,
        VERDICT_LEGITIMATE: SITUATION_LEGITIMATE,
    }[verdict]
    return RiskAssessment(
        level=final_level,
        model_level=model_level,
        raised_by_indicators=raised_by_indicators,
        situation=situation,
        explanation=explanation,
        recommendations=RECOMMENDATIONS[recommendation_situation],
        uncertainty_reason=reason,
        score=score,
        verdict=verdict,
        evidence=evidence,
        unavailable_evidence=unavailable,
    )
