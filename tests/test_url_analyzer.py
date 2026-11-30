import pytest

from src.url_analyzer import MALFORMED_WARNING, analyse_message_urls, analyse_url, extract_urls

SETTINGS = {
    "max_url_length": 75,
    "max_subdomains": 3,
    "max_urls_to_analyse": 20,
    "shorteners": ["bit.ly", "tinyurl.com"],
    "suspicious_hostname_words": ["login", "verify"],
}


def warnings_text(url):
    return " ".join(analyse_url(url, SETTINGS).warnings).lower()


def test_message_without_url():
    assert extract_urls("Hi, see you at 5pm. Bring the notes.") == []
    assert analyse_message_urls("No links here.", SETTINGS) == []
    assert extract_urls(None) == []


def test_urls_are_extracted_in_order_without_trailing_punctuation():
    text = "Go to https://example.com/a, then www.test.org. Or bit.ly/xyz!"
    assert extract_urls(text) == ["https://example.com/a", "www.test.org", "bit.ly/xyz"]


def test_extracts_adjacent_and_multiple_urls_without_losing_order():
    text = "https://one.example/a,https://two.example/b and shop.example.co.uk/order"
    assert extract_urls(text) == [
        "https://one.example/a",
        "https://two.example/b",
        "shop.example.co.uk/order",
    ]


def test_url_extraction_respects_limit():
    assert extract_urls("a.example b.example c.example", max_urls=2) == [
        "a.example",
        "b.example",
    ]
    assert extract_urls("a.example", max_urls=0) == []


def test_email_addresses_are_not_treated_as_urls():
    assert extract_urls("Contact support@bank-help.com for help") == []


def test_common_attachment_names_are_not_treated_as_urls():
    assert extract_urls("Please see report.pdf and archive.zip.") == []


def test_duplicate_urls_reported_once():
    assert extract_urls("http://a.com http://a.com") == ["http://a.com"]


def test_normal_url_has_no_warnings():
    report = analyse_url("https://www.example.com/about", SETTINGS)
    assert report.hostname == "www.example.com"
    assert report.warnings == []
    assert not report.has_warnings


def test_http_and_https_are_reported_without_treating_https_as_trust():
    secure = analyse_url("https://example.com/about", SETTINGS)
    plain = analyse_url("http://example.com/about", SETTINGS)

    assert secure.scheme == "https" and secure.warnings == []
    assert "does not establish" in secure.security_notes[0]
    assert plain.scheme == "http" and plain.warnings == []
    assert "does not establish" in plain.security_notes[0]


def test_ip_address_host():
    report = analyse_url("http://192.168.10.5/login.php", SETTINGS)
    assert "ip address" in warnings_text("http://192.168.10.5/login.php")
    assert report.warning_details[0].code == "ip_address_host"
    assert report.warning_details[0].evidence == "192.168.10.5"


def test_nonstandard_numeric_ip_host():
    report = analyse_url("http://2130706433/", SETTINGS)
    assert any(item.code == "numeric_ip_host" for item in report.warning_details)


def test_url_shortener():
    for url in ("bit.ly/abc123", "https://www.tinyurl.com/xyz"):
        report = analyse_url(url, SETTINGS)
        assert "shortener" in " ".join(report.warnings).lower()
        assert any(item.code == "url_shortener" for item in report.warning_details)


def test_long_url():
    assert "long" in warnings_text("https://example.com/" + "a" * 100)


def test_at_sign_hides_real_destination():
    report = analyse_url("http://paypal.com@evil.example/login", SETTINGS)
    assert report.hostname == "evil.example"
    assert any("@" in w for w in report.warnings)


def test_excessive_subdomains():
    assert "subdomains" in warnings_text("http://a.b.c.d.example.com/")


def test_misleading_domain_structure_is_reported():
    report = analyse_url("https://paypal.com.attacker.example/", SETTINGS)
    assert any(item.code == "misleading_domain_structure" for item in report.warning_details)


def test_suspicious_hostname_words():
    assert "login" in warnings_text("http://secure-login-example.com")


def test_punycode_domain():
    assert "look-alike" in warnings_text("http://xn--pple-43d.com")


def test_mixed_script_domain_is_reported():
    report = analyse_url("https://раypal.example/", SETTINGS)
    assert any(item.code == "lookalike_domain" for item in report.warning_details)
    assert any(item.code == "mixed_script_hostname" for item in report.warning_details)


def test_encoded_scheme_path_and_external_redirect_are_reported():
    report = analyse_url(
        "https%3A%2F%2Fexample.com%2Fsecure-login?next=https%3A%2F%2Fevil.example",
        SETTINGS,
    )
    codes = {item.code for item in report.warning_details}
    assert report.scheme == "https"
    assert {"encoded_scheme", "encoded_delimiter", "suspicious_path",
            "external_redirect_parameter"} <= codes
    assert all(item.evidence for item in report.warning_details)


def test_double_encoded_and_invalid_percent_sequences_are_reported():
    double_encoded = analyse_url("https://example.com/%252e%252e", SETTINGS)
    invalid = analyse_url("https://example.com/%2", SETTINGS)

    assert any(item.code == "double_encoded_delimiter" for item in double_encoded.warning_details)
    assert any(item.code == "invalid_percent_encoding" for item in invalid.warning_details)


def test_legitimate_path_and_tracking_parameters_are_not_flagged():
    report = analyse_url(
        "https://shop.example.com/orders?id=42&utm_source=email&utm_campaign=receipt",
        SETTINGS,
    )
    assert report.warnings == []
    assert report.warning_details == []


@pytest.mark.parametrize("bad_url", ["http://[not-an-ip/path", "http://", "https://:80", "www."])
def test_malformed_urls_do_not_crash(bad_url):
    report = analyse_url(bad_url, SETTINGS)
    assert report.warnings == [MALFORMED_WARNING]


def test_malformed_url_inside_message_does_not_crash():
    reports = analyse_message_urls("Click http://[broken now", SETTINGS)
    assert len(reports) == 1 and reports[0].has_warnings


def test_invalid_port_is_reported_as_malformed():
    report = analyse_url("https://example.com:99999/", SETTINGS)
    assert report.warnings == [MALFORMED_WARNING]
    assert report.warning_details[0].code == "malformed_url"


def test_default_settings_load_from_config():
    # Uses config/settings.json
    assert analyse_url("https://bit.ly/x").has_warnings
