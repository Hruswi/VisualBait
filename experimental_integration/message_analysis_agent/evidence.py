from __future__ import annotations

import re
from typing import Iterable

from src.context_analysis import analyse_context
from src.suspicious_phrases import find_suspicious_phrases
from src.url_analyzer import analyse_message_urls

_NON_VISIBLE_HTML_RE = re.compile(
    r"<(script|style)\b[^>]*>.*?(?:</\1\s*>|$)",
    re.IGNORECASE | re.DOTALL,
)
_HTML_TAG_RE = re.compile(r"<[^>]+>")


def _mask_removed_html(match: re.Match[str]) -> str:
    return "".join(
        character if character in "\r\n" else " "
        for character in match.group(0)
    )


def strip_non_visible_html(message: str) -> str:
    return _NON_VISIBLE_HTML_RE.sub(_mask_removed_html, message)


def collect_heuristic_evidence(message: str) -> dict:
    url_source = strip_non_visible_html(message)
    visible_text = _HTML_TAG_RE.sub(_mask_removed_html, url_source)
    context = analyse_context(visible_text)
    phrases = find_suspicious_phrases(visible_text)
    urls = analyse_message_urls(url_source)

    context_evidence = [
        {
            "source": "context_analysis",
            "category": item.category,
            "description": item.description,
            "matched_text": item.matched_text,
            "start": item.start,
            "end": item.end,
        }
        for item in context
    ]
    phrase_evidence = [
        {
            "source": "suspicious_phrases",
            "category": item.category,
            "description": item.description,
            "phrase": item.phrase,
            "matched_text": item.matched_text,
            "occurrences": len(item.spans),
        }
        for item in phrases
    ]
    url_evidence = []
    extracted_url_evidence = []
    url_warnings = []
    for report in urls:
        extracted_url_evidence.append({
            "url": report.url,
            "scheme": report.scheme,
            "security_notes": list(report.security_notes),
        })
        for detail in report.warning_details:
            url_evidence.append({
                "source": "url_analysis",
                "category": detail.code,
                "description": detail.description,
                "evidence": detail.evidence,
                "url": report.url,
            })
        if report.has_warnings:
            url_warnings.append({
                "url": report.url,
                "warnings": list(report.warnings),
            })

    warnings = []
    if context:
        warnings.append("The message contains social-engineering or urgency patterns.")
    if phrases:
        warnings.append("One or more configured suspicious phrases were found.")
    if url_warnings:
        warnings.append("One or more URLs produced structural warning signals.")

    return {
        "context": context_evidence,
        "suspicious_phrases": phrase_evidence,
        "extracted_urls": extracted_url_evidence,
        "urls": url_evidence,
        "warnings": warnings,
        "url_warnings": url_warnings,
    }


def collect_model_evidence(
    supporting_terms: Iterable[str],
    opposing_terms: Iterable[str],
) -> list[dict]:
    evidence = []
    for term in supporting_terms:
        evidence.append({
            "source": "linear_svm",
            "category": "supporting_weight",
            "description": "Present weighted term associated by the SVM with phishing.",
            "evidence": term,
        })
    for term in opposing_terms:
        evidence.append({
            "source": "linear_svm",
            "category": "opposing_weight",
            "description": "Present weighted term associated by the SVM with legitimate text.",
            "evidence": term,
        })
    return evidence
