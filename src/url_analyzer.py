"""Inspect URL text for structural warning signs without contacting destinations.

All parsing and decoding is local. Links are never opened, resolved, or sent
to an external service. Structural findings are evidence, not proof of harm.
"""

import ipaddress
import re
import unicodedata
from dataclasses import dataclass, field
from urllib.parse import parse_qsl, unquote, urlsplit

from src.config import load_settings

_URL_PREFIX = r"(?:https?://|https?%3a%2f%2f|www\.)"
_URL_PREFIX_PATTERN = re.compile(_URL_PREFIX, re.IGNORECASE)
_FULL_URL = (
    _URL_PREFIX
    + r"[^\s<>\"'(){},]+?"
    + r"(?=(?:https?://|https?%3a%2f%2f|www\.)|[\s<>\"'(){},]|$)"
)
_BARE_DOMAIN = (
    r"(?<![@\w.-])(?:[a-z0-9-]+\.)+"
    r"(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})"
    r"(?:/[^\s<>\"'(){}\[\],]*)?(?![\w@-])"
)
URL_PATTERN = re.compile(f"{_FULL_URL}|{_BARE_DOMAIN}", re.IGNORECASE)
_TRAILING_PUNCTUATION = ".,;:!?'\")]}>"
_BRACKET_PAIRS = {")": "(", "]": "[", "}": "{"}
_HAS_SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*://", re.IGNORECASE)
_HTTP_SCHEME = re.compile(r"^https?://", re.IGNORECASE)
_ENCODED_SCHEME = re.compile(r"^https?%3a%2f%2f", re.IGNORECASE)
_INVALID_PERCENT_ESCAPE = re.compile(r"%(?![0-9a-f]{2})", re.IGNORECASE)
_ENCODED_DELIMITER = re.compile(r"%(?:2f|5c|2e|40|3a|25)", re.IGNORECASE)
_DOUBLE_ENCODED_DELIMITER = re.compile(r"%25(?:2f|5c|2e|40|3a)", re.IGNORECASE)
_SUSPICIOUS_PATH = re.compile(
    r"(?:^|/)(?:secure-login|account-verify|verify-account|password-reset|"
    r"reset-password|webscr|wp-login)(?:/|$|[._-])",
    re.IGNORECASE,
)
_NUMERIC_HOST = re.compile(r"^(?:(?:0x[0-9a-f]+|\d+)\.)*(?:0x[0-9a-f]+|\d+)$", re.IGNORECASE)
_DOMAIN_LIKE_LABELS = {
    "com", "net", "org", "info", "biz", "co", "gov", "edu", "mil",
}
_NON_DOMAIN_SUFFIXES = {
    "csv", "css", "dmg", "doc", "docx", "exe", "gif", "htm", "html", "jpeg",
    "jpg", "js", "log", "mp3", "mp4", "pdf", "png", "ppt", "pptx", "txt",
    "xls", "xlsx", "zip",
}
_REDIRECT_KEYS = {
    "continue", "dest", "destination", "goto", "next", "redirect",
    "redirect_uri", "redirect_url", "return", "return_to", "return_url", "url",
}
_SENSITIVE_QUERY_KEYS = {"password", "passwd", "otp", "pin", "cvv", "ssn"}
_MAX_URL_INSPECTION_LENGTH = 8192
_MAX_QUERY_FIELDS = 100

MALFORMED_WARNING = "The URL is malformed, so its destination could not be read."


@dataclass(frozen=True)
class UrlWarning:
    code: str
    description: str
    evidence: str


@dataclass
class UrlReport:
    url: str
    hostname: str | None
    warnings: list[str] = field(default_factory=list)
    warning_details: list[UrlWarning] = field(default_factory=list)
    scheme: str | None = None
    security_notes: list[str] = field(default_factory=list)

    @property
    def has_warnings(self) -> bool:
        return bool(self.warnings)


def _strip_trailing_punctuation(url: str) -> str:
    """Strip sentence punctuation while retaining balanced URL brackets."""
    while url and url[-1] in _TRAILING_PUNCTUATION:
        closing = url[-1]
        if closing in _BRACKET_PAIRS and url.count(_BRACKET_PAIRS[closing]) >= url.count(closing):
            break
        url = url[:-1]
    return url


def extract_urls(text, max_urls: int = 20) -> list[str]:
    """Return unique URL-like strings in order, including adjacent links."""
    if not isinstance(text, str) or max_urls <= 0:
        return []

    urls = []
    seen = set()
    for match in URL_PATTERN.finditer(text):
        url = _strip_trailing_punctuation(match.group(0))
        if url and not _URL_PREFIX_PATTERN.match(url):
            bare_host = re.split(r"[/;?#]", url, maxsplit=1)[0]
            if bare_host.rsplit(".", 1)[-1].casefold() in _NON_DOMAIN_SUFFIXES:
                continue
        if url and url not in seen:
            urls.append(url)
            seen.add(url)
            if len(urls) >= max_urls:
                break
    return urls


def _is_ip_address(hostname: str) -> bool:
    try:
        ipaddress.ip_address(hostname)
        return True
    except ValueError:
        return False


def _add_warning(warnings: list[str], details: list[UrlWarning], code: str,
                 description: str, evidence: str) -> None:
    warnings.append(description)
    details.append(UrlWarning(code, description, evidence))


def _malformed_report(url: str, evidence: str | None = None) -> UrlReport:
    return UrlReport(
        url=url,
        hostname=None,
        warnings=[MALFORMED_WARNING],
        warning_details=[UrlWarning("malformed_url", MALFORMED_WARNING, evidence or url)],
    )


def _valid_hostname(hostname: str) -> bool:
    labels = hostname.rstrip(".").split(".")
    if len(labels) < 2:
        return False
    for label in labels:
        if not label or len(label) > 63 or label.startswith("-") or label.endswith("-"):
            return False
        if not all(char.isalnum() or char == "-" for char in label):
            return False
        try:
            label.encode("idna")
        except UnicodeError:
            return False
    return True


def _mixed_scripts(hostname: str) -> bool:
    scripts = set()
    for character in hostname:
        if not character.isalpha():
            continue
        name = unicodedata.name(character, "")
        for script in ("LATIN", "CYRILLIC", "GREEK"):
            if script in name:
                scripts.add(script)
                break
    return len(scripts) > 1


def _analyse_query(query: str, warnings: list[str], details: list[UrlWarning]) -> None:
    if not query:
        return

    raw_fields = query.split("&")
    if len(raw_fields) > _MAX_QUERY_FIELDS:
        description = "Contains an unusually large number of query parameters."
        _add_warning(warnings, details, "excessive_query_parameters",
                     description, f"{len(raw_fields)} parameters")
        return

    try:
        parameters = parse_qsl(query, keep_blank_values=True, max_num_fields=_MAX_QUERY_FIELDS)
    except ValueError:
        description = "Query parameters could not be safely inspected."
        _add_warning(warnings, details, "malformed_query", description, query[:160])
        return

    raw_pairs = iter(raw_fields)
    for key, value in parameters:
        raw_pair = next(raw_pairs, key)[:160]
        normalized_key = key.casefold()
        if normalized_key in _SENSITIVE_QUERY_KEYS:
            description = "Contains a query parameter named like sensitive information."
            _add_warning(warnings, details, "sensitive_query_parameter", description, raw_pair)
        if normalized_key in _REDIRECT_KEYS and value:
            decoded_value = unquote(value)
            if decoded_value.startswith("//") or _HAS_SCHEME.match(decoded_value):
                description = "Contains a redirect parameter pointing to another URL."
                _add_warning(warnings, details, "external_redirect_parameter", description, raw_pair)


def analyse_url(url: str, url_settings: dict | None = None) -> UrlReport:
    """Check one URL's structure; malformed or oversized inputs never trigger network access."""
    settings = url_settings or load_settings()["url"]
    if not isinstance(url, str) or not url.strip():
        return _malformed_report(str(url))
    if len(url) > _MAX_URL_INSPECTION_LENGTH:
        description = f"URL is too long to inspect safely ({len(url)} characters)."
        return UrlReport(
            url=url,
            hostname=None,
            warnings=[description],
            warning_details=[UrlWarning("url_inspection_limit", description, f"{len(url)} characters")],
        )

    warnings: list[str] = []
    details: list[UrlWarning] = []
    security_notes: list[str] = []
    encoded_scheme = bool(_ENCODED_SCHEME.match(url))
    parse_url = unquote(url) if encoded_scheme else url

    if encoded_scheme:
        description = "URL scheme is percent-encoded, which can obscure its destination."
        _add_warning(warnings, details, "encoded_scheme", description, url[:32])

    to_parse = parse_url if _HAS_SCHEME.match(parse_url) else f"http://{parse_url}"
    try:
        parts = urlsplit(to_parse)
        hostname = parts.hostname
        parts.port  # Access validates that any supplied port is numeric and in range.
    except (ValueError, UnicodeError):
        return _malformed_report(url)

    if not hostname:
        return _malformed_report(url)

    encoded_hostname = "%" in hostname
    inspected_hostname = unquote(hostname) if encoded_hostname else hostname
    is_ip = _is_ip_address(inspected_hostname)
    is_nonstandard_numeric_ip = bool(_NUMERIC_HOST.fullmatch(inspected_hostname)) and not is_ip
    if not is_ip and not is_nonstandard_numeric_ip and not _valid_hostname(inspected_hostname):
        return _malformed_report(url)

    explicit_scheme = parts.scheme.casefold() if _HTTP_SCHEME.match(parse_url) else None
    report = UrlReport(
        url=url,
        hostname=hostname,
        warnings=warnings,
        warning_details=details,
        scheme=explicit_scheme,
        security_notes=security_notes,
    )

    if explicit_scheme == "https":
        security_notes.append(
            "HTTPS protects the connection in transit but does not establish that the destination is trustworthy."
        )
    elif explicit_scheme == "http":
        security_notes.append(
            "HTTP does not indicate transport encryption; this alone does not establish that the URL is malicious."
        )
    else:
        security_notes.append("No HTTP or HTTPS scheme was explicitly provided.")

    if encoded_hostname:
        description = "Hostname contains percent-encoded characters that may obscure its spelling."
        _add_warning(warnings, details, "encoded_hostname", description, hostname)

    if is_ip or is_nonstandard_numeric_ip:
        if is_ip:
            description = "Uses an IP address instead of a domain name."
            code = "ip_address_host"
        else:
            description = "Uses a non-standard numeric host that may represent an IP address."
            code = "numeric_ip_host"
        _add_warning(warnings, details, code, description, hostname)

    if "@" in parts.netloc:
        description = (
            f"Contains '@' before the address, which can disguise the real destination ({hostname})."
        )
        _add_warning(warnings, details, "userinfo_destination_trick", description, parts.netloc)

    normalized_host = inspected_hostname.rstrip(".").casefold()
    shorteners = settings["shorteners"]
    if any(normalized_host == shortener or normalized_host.endswith("." + shortener)
           for shortener in shorteners):
        description = "Uses a URL shortener, which hides the real destination."
        _add_warning(warnings, details, "url_shortener", description, hostname)

    if len(url) > settings["max_url_length"]:
        description = f"Unusually long URL ({len(url)} characters)."
        _add_warning(warnings, details, "long_url", description, f"{len(url)} characters")

    if not is_ip and not is_nonstandard_numeric_ip:
        labels = normalized_host.split(".")
        subdomain_count = len(labels) - 2
        if subdomain_count > settings["max_subdomains"]:
            description = f"Has many subdomains ({subdomain_count}), which can imitate a trusted site."
            _add_warning(warnings, details, "excessive_subdomains", description, hostname)

        if "xn--" in normalized_host or not inspected_hostname.isascii():
            description = "Uses special or look-alike characters in the domain name."
            _add_warning(warnings, details, "lookalike_domain", description, hostname)
        if _mixed_scripts(inspected_hostname):
            description = "Hostname mixes writing systems, which can imitate another domain."
            _add_warning(warnings, details, "mixed_script_hostname", description, hostname)

        if any(label in _DOMAIN_LIKE_LABELS for label in labels[:-2]):
            description = "Contains a domain-like label inside the hostname before its final domain."
            _add_warning(warnings, details, "misleading_domain_structure", description, hostname)

        words = [word for word in settings["suspicious_hostname_words"]
                 if word.casefold() in normalized_host]
        if words:
            description = (
                "Domain name contains words often used to look official: " + ", ".join(words) + "."
            )
            _add_warning(warnings, details, "official_sounding_hostname", description, hostname)

    if "\\" in url:
        description = "Contains a backslash that may be interpreted inconsistently in a URL."
        _add_warning(warnings, details, "backslash_obfuscation", description, "\\")

    if _INVALID_PERCENT_ESCAPE.search(url):
        description = "Contains an incomplete or invalid percent-encoding sequence."
        _add_warning(warnings, details, "invalid_percent_encoding", description,
                     _INVALID_PERCENT_ESCAPE.search(url).group(0))

    double_encoded = _DOUBLE_ENCODED_DELIMITER.search(url)
    if double_encoded:
        description = "Contains double-encoded URL delimiters that may obscure its structure."
        _add_warning(warnings, details, "double_encoded_delimiter", description, double_encoded.group(0))
    else:
        encoded_delimiter = _ENCODED_DELIMITER.search(url)
        if encoded_delimiter:
            description = "Contains percent-encoded URL delimiters that may obscure its structure."
            _add_warning(warnings, details, "encoded_delimiter", description, encoded_delimiter.group(0))

    decoded_path = unquote(parts.path)
    suspicious_path = _SUSPICIOUS_PATH.search(decoded_path)
    if suspicious_path:
        description = "Path contains a pattern commonly used in account or credential prompts."
        _add_warning(warnings, details, "suspicious_path", description, parts.path[:160])

    _analyse_query(parts.query, warnings, details)
    return report


def analyse_message_urls(text, url_settings: dict | None = None) -> list[UrlReport]:
    """Extract and inspect URLs from a message without contacting their hosts."""
    settings = url_settings or load_settings()["url"]
    return [
        analyse_url(url, settings)
        for url in extract_urls(text, settings["max_urls_to_analyse"])
    ]
