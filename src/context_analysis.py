"""Detect contextual and social-engineering indicators in message text.

These indicators describe language patterns, not proof of malicious intent or
the sender's identity. Every finding includes the exact text that matched.
"""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ContextIndicator:
    category: str
    description: str
    matched_text: str
    start: int
    end: int


_RULES = [
    (
        "urgency",
        "time pressure language",
        re.compile(
            r"\b(?:urgent(?:ly)?|immediately|right away|act now|respond now|"
            r"within\s+\d+\s+(?:minutes?|hours?|days?)|expires?\s+(?:today|soon)|"
            r"final\s+(?:notice|warning)|last\s+chance)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "account_threat",
        "a threat or warning about account or service access",
        re.compile(
            r"\b(?:(?:your\s+)?(?:account|card|service|access|profile|benefits?)"
            r"[^\n.!?]{0,35}\b(?:will|may|might|could|would)\b[^\n.!?]{0,20}"
            r"\b(?:suspend(?:ed|ing)?|block(?:ed|ing)?|close[sd]?|"
            r"terminat(?:ed|ion)|deactivat(?:ed|ion)|restrict(?:ed|ion)|lock(?:ed)?)\b|"
            r"(?:will|may|might|could|would)\b[^\n.!?]{0,30}"
            r"\b(?:suspend|block|close|terminate|deactivate|restrict|lock)\b"
            r"[^\n.!?]{0,20}\b(?:account|card|service|access|profile|benefits?)\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "sensitive_information_request",
        "a request to provide sensitive credentials or financial details",
        re.compile(
            r"\b(?:(?:send|share|provide|reply\s+with|enter|submit|type|give|"
            r"disclose|upload|ask\s+for|request)\b[^\n.!?]{0,45}"
            r"\b(?:your\s+)?(?:password|passcode|pin|one[- ]time password|otp|"
            r"verification code|security code|bank details|card number|cvv|"
            r"social security number|ssn|login credentials|account credentials)\b|"
            r"(?:password|passcode|pin|one[- ]time password|otp|verification code|"
            r"security code|bank details|card number|cvv|social security number|"
            r"ssn|login credentials|account credentials)"
            r"[^\n.!?]{0,45}\b(?:send|share|provide|reply\s+with|enter|submit|"
            r"type|give|disclose|upload|ask\s+for|request)\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "account_verification_request",
        "a request to verify or update an account, identity, or personal details",
        re.compile(
            r"\b(?:(?:verify|confirm|validate|update|reactivate|unlock|restore|review)"
            r"\b[^\n.!?]{0,40}\b(?:your\s+)?(?:account|identity|details|information|"
            r"profile|kyc|security|verification)\b|"
            r"(?:account|identity|details|information|profile|kyc|security|verification)"
            r"\b[^\n.!?]{0,40}\b(?:verify|confirm|validate|update|reactivate|"
            r"unlock|restore|review)\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "reward_bait",
        "prize, reward, or unexpected-benefit language",
        re.compile(
            r"\b(?:you\s+(?:(?:have|'ve)\s+)?won|winner\b|claim\b[^\n.!?]{0,35}"
            r"\b(?:prize|reward|gift|bonus|cash)\b|selected\b[^\n.!?]{0,35}"
            r"\b(?:win|receive|claim|reward|prize)\b|free\s+(?:gift|prize|reward)|"
            r"cash\s+prize)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "payment_pressure",
        "a request or pressure to pay, transfer, or send money",
        re.compile(
            r"\b(?:pay\s+now|payment\s+required|processing\s+fee|release\s+fee|"
            r"wire\s+transfer|gift\s+cards?|bitcoin|cryptocurrency|"
            r"(?:pay|send|transfer|wire|deposit)\b[^\n.!?]{0,40}"
            r"\b(?:fee|money|payment|funds|amount|gift cards?|account))\b",
            re.IGNORECASE,
        ),
    ),
    (
        "authority_action",
        "an authority or organization claim paired with a requested action; the sender is not verified",
        re.compile(
            r"\b(?:(?:your\s+)?(?:bank|government|tax department|police|customs|"
            r"court|human resources|hr department|ceo|it support|security team|"
            r"customer support|delivery company|postal service|social security)"
            r"[^\n.!?]{0,70}\b(?:verify|confirm|click|reply|send|pay|transfer|"
            r"provide|enter|call|update)\b|"
            r"(?:verify|confirm|click|reply|send|pay|transfer|provide|enter|call|update)"
            r"\b[^\n.!?]{0,70}\b(?:bank|government|tax department|police|customs|"
            r"court|human resources|hr department|ceo|it support|security team|"
            r"customer support|delivery company|postal service|social security)\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "emotional_pressure",
        "secrecy, emergency, or emotional-pressure language",
        re.compile(
            r"\b(?:don't tell anyone|do not tell anyone|keep this (?:secret|confidential)|"
            r"keep it confidential|secret between us|family emergency|medical emergency|"
            r"only you can help|i(?:'m| am) in trouble|i need (?:your )?help urgently|"
            r"someone is in danger)\b",
            re.IGNORECASE,
        ),
    ),
]

_NEGATED_ACTION = re.compile(
    r"\b(?:never|do\s+not|don't|should\s+not|shouldn't|avoid|no\s+need\s+to)"
    r"\b[^.!?]{0,28}$",
    re.IGNORECASE,
)
_ACTION_CATEGORIES = {
    "sensitive_information_request",
    "account_verification_request",
    "payment_pressure",
}


def _is_negated_action(text: str, start: int) -> bool:
    """Avoid treating explicit warnings not to act as requests to act."""
    prefix = text[max(0, start - 36):start]
    return _NEGATED_ACTION.search(prefix) is not None


def analyse_context(text) -> list[ContextIndicator]:
    """Return contextual indicators with exact evidence spans from the input."""
    if not isinstance(text, str) or not text.strip():
        return []

    findings = []
    for category, description, pattern in _RULES:
        for match in pattern.finditer(text):
            if category in _ACTION_CATEGORIES and _is_negated_action(text, match.start()):
                continue
            findings.append(ContextIndicator(
                category=category,
                description=description,
                matched_text=match.group(0),
                start=match.start(),
                end=match.end(),
            ))
    return sorted(findings, key=lambda finding: (finding.start, finding.end, finding.category))
