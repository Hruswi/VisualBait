import pytest

from src.context_analysis import analyse_context


def categories(text):
    return {finding.category for finding in analyse_context(text)}


def test_empty_and_non_text_inputs_have_no_findings():
    assert analyse_context("") == []
    assert analyse_context(" \n\t ") == []
    assert analyse_context(None) == []
    assert analyse_context(123) == []


def test_detects_urgency_and_account_threat_in_original_case():
    text = "FINAL NOTICE: Your account will be blocked within 24 hours."
    findings = analyse_context(text)

    assert {"urgency", "account_threat"} <= categories(text)
    assert all(text[item.start:item.end] == item.matched_text for item in findings)
    assert any(item.matched_text == "FINAL NOTICE" for item in findings)
    assert any(item.matched_text == "Your account will be blocked" for item in findings)


def test_detects_sensitive_information_request_but_not_safety_warning():
    assert "sensitive_information_request" in categories("Reply with your OTP to continue.")
    assert "sensitive_information_request" not in categories("Never share your OTP with anyone.")
    assert "sensitive_information_request" not in categories("Do not enter your password here.")


def test_detects_account_verification_request():
    assert "account_verification_request" in categories("Please verify your account today.")
    assert "account_verification_request" not in categories("Your account is active.")


def test_detects_reward_and_payment_pressure_indicators():
    text = "You have won a free gift. Pay now to receive it."
    assert {"reward_bait", "payment_pressure"} <= categories(text)


def test_detects_authority_claim_with_action_not_bare_authority_mention():
    assert "authority_action" in categories("Your bank asks you to verify your account.")
    assert "authority_action" not in categories("I called my bank about a statement.")


def test_detects_secrecy_and_emergency_language():
    text = "Family emergency. Keep this secret between us."
    findings = [item for item in analyse_context(text) if item.category == "emotional_pressure"]
    assert len(findings) == 2
    assert {item.matched_text for item in findings} == {
        "Family emergency",
        "Keep this secret",
    }


@pytest.mark.parametrize("text", [
    "Your bank OTP is 123456. Never share it with anyone.",
    "Your email verification code is 123456. Do not share it.",
    "Your payment of 18 dollars was received for account ending 1234.",
    "We temporarily locked your account after several failed login attempts. "
    "Use the official app if this was not you.",
    "Your account warning is available in the bank app. Contact support using "
    "the number on your card.",
])
def test_benign_otp_verification_payment_and_account_notices_are_not_requests(text):
    assert analyse_context(text) == []


def test_findings_are_ordered_and_do_not_rewrite_the_message():
    text = "Act now! Verify your account and send your password."
    findings = analyse_context(text)

    assert [item.start for item in findings] == sorted(item.start for item in findings)
    assert all(item.start < item.end for item in findings)
    assert all(text[item.start:item.end] == item.matched_text for item in findings)
