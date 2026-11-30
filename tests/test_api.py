"""Tests for the web API in api.py (FastAPI's test client, no browser needed).

Wording and risk tests use the toy model from conftest.py with a thresholds
file built around its actual score, so each case is deterministic. Tests that
need the real trained model are skipped until train_model.py has been run.
"""

import json

import pytest
from fastapi.testclient import TestClient

import api
from src import config
from src.phishing_detector import PhishingDetector, Prediction

needs_model = pytest.mark.skipif(not config.MODEL_PATH.exists(), reason="run train_model.py first")
CARD_MESSAGE = "see you at lunch tomorrow http://192.168.0.1/notes"


@pytest.fixture
def client():
    api.reset_detector()
    yield TestClient(api.app)
    api.reset_detector()


def use_toy_model(monkeypatch, tmp_path, toy_model_files, thresholds):
    path = tmp_path / "api_thresholds.json"
    path.write_text(json.dumps(thresholds))
    monkeypatch.setattr(config, "MODEL_PATH", toy_model_files[0])
    monkeypatch.setattr(config, "THRESHOLDS_PATH", path)
    api.reset_detector()


def toy_score(toy_model_files):
    return PhishingDetector(*toy_model_files).predict(CARD_MESSAGE).phishing_score


# ---------- real model ----------

@needs_model
def test_meta_lists_thresholds_examples_and_results(client):
    meta = client.get("/api/meta").json()
    stored = json.loads(config.THRESHOLDS_PATH.read_text())
    assert meta["thresholds"]["display"] == {
        "classification": f"{stored['classification_threshold']:.4f}",
        "medium": f"{stored['medium_threshold']:.4f}",
        "high": f"{stored['high_threshold']:.4f}",
    }
    assert meta["thresholds"]["source"] == "validation"
    assert meta["thresholds"]["classification_uncertainty_margin"] == 0.05
    assert len(meta["examples"]) == 5
    assert {"overall", "email", "sms"} <= set(meta["test_results"])


@needs_model
def test_email_analysis_returns_every_section(client):
    body = client.post("/api/analyse", json={
        "channel": "email", "subject": "Team update",
        "message": "Please click here to verify your account: http://192.168.0.1/login"}).json()
    assert body["channel"] == "email"
    assert body["verdict"]["title"]
    assert 0 <= body["prediction"]["score"] <= 1
    assert len(body["prediction"]["score_display"]) >= 6
    assert body["risk"]["level"] in {"Low", "Medium", "High", "Critical"}
    assert 0 <= body["risk"]["score"] <= body["risk"]["score_max"] == 100
    assert body["verdict"]["category"] in {
        "Phishing", "Legitimate", "Suspicious", "Inconclusive",
    }
    assert [p["phrase"] for p in body["phrases"]] == ["click here", "verify your account"]
    context = next(i for i in body["context_indicators"]
                   if i["category"] == "account_verification_request")
    original = "Team update\nPlease click here to verify your account: http://192.168.0.1/login"
    assert original[context["start"]:context["end"]] == context["matched_text"]
    assert body["urls"][0]["hostname"] == "192.168.0.1" and body["urls"][0]["warnings"]
    assert body["urls"][0]["scheme"] == "http"
    assert body["urls"][0]["warning_details"][0]["code"] == "ip_address_host"
    assert body["urls"][0]["warning_details"][0]["evidence"] == "192.168.0.1"
    assert body["urls"][0]["security_notes"]
    assert body["risk"]["recommendations"]
    # The segments rebuild the original text exactly, subject first
    assert "".join(s["text"] for s in body["segments"]).startswith("Team update\nPlease click here")


@needs_model
def test_sms_analysis_without_url_ignores_subject(client):
    body = client.post("/api/analyse", json={
        "channel": "sms", "subject": "click here", "message": "Running late, see you at 7"}).json()
    assert body["urls"] == [] and body["phrases"] == []
    assert "".join(s["text"] for s in body["segments"]) == "Running late, see you at 7"


@needs_model
def test_html_in_a_message_comes_back_as_plain_text(client):
    body = client.post("/api/analyse", json={"channel": "sms", "message": "<b>click here</b> now"}).json()
    assert {"text": "click here", "flagged": True} in body["segments"]
    assert body["segments"][0] == {"text": "<b>", "flagged": False}  # raw text, never HTML


def test_context_indicator_is_serialized_without_changing_prediction_or_risk(client, monkeypatch):
    class FixedDetector:
        thresholds = {
            "classification_threshold": 0.5,
            "medium_threshold": 0.3,
            "high_threshold": 0.8,
        }

        def predict(self, message, subject=None):
            return Prediction("legitimate", 0.1, 0.5)

    monkeypatch.setattr(api, "get_detector", lambda: FixedDetector())
    message = (
        "Act now: https://paypal.com.attacker.example/secure-login, "
        "https://shop.example.com/orders?id=42"
    )
    response = client.post("/api/analyse", json={"channel": "sms", "message": message})

    assert response.status_code == 200
    body = response.json()
    assert body["context_indicators"] == [{
        "category": "urgency",
        "description": "time pressure language",
        "matched_text": "Act now",
        "start": 0,
        "end": 7,
    }]
    assert body["prediction"]["label"] == "legitimate"
    assert len(body["urls"]) == 2
    url = body["urls"][0]
    assert url["scheme"] == "https"
    assert url["warnings"]
    assert any(item["code"] == "misleading_domain_structure"
               for item in url["warning_details"])
    assert all(item["evidence"] for item in url["warning_details"])
    assert body["urls"][1]["warnings"] == []


def test_api_returns_scored_evidence_and_canonical_suspicious_verdict(client, monkeypatch):
    class FixedDetector:
        thresholds = {
            "classification_threshold": 0.5,
            "medium_threshold": 0.3,
            "high_threshold": 0.8,
        }

        def predict(self, message, subject=None):
            return Prediction("legitimate", 0.1, 0.5)

    monkeypatch.setattr(api, "get_detector", lambda: FixedDetector())
    response = client.post("/api/analyse", json={
        "channel": "sms",
        "message": "Act now! Your account will be blocked: http://192.168.1.5/login",
    })

    assert response.status_code == 200
    body = response.json()
    assert body["verdict"]["category"] == "Suspicious"
    assert body["verdict"]["title"] == "Suspicious"
    assert body["risk"]["level"] == "High"
    assert {item["source"] for item in body["risk"]["evidence"]} >= {"machine_learning", "context", "url"}
    assert "Act now" in body["risk"]["explanation"]
    assert body["risk"]["recommendations"]


@pytest.mark.parametrize("score, label", [(0.49, "legitimate"), (0.51, "phishing")])
def test_near_threshold_prediction_is_presented_as_inconclusive(client, monkeypatch, score, label):
    class FixedDetector:
        thresholds = {
            "classification_threshold": 0.5,
            "medium_threshold": 0.3,
            "high_threshold": 0.8,
        }
        uncertainty_margin = 0.05

        def predict(self, message, subject=None):
            return Prediction(label, score, 0.5, self.uncertainty_margin)

    monkeypatch.setattr(api, "get_detector", lambda: FixedDetector())
    response = client.post("/api/analyse", json={"channel": "sms", "message": "A message"})

    assert response.status_code == 200
    body = response.json()
    assert body["prediction"]["label"] == label
    assert body["prediction"]["decision"] == "inconclusive"
    assert body["prediction"]["is_uncertain"] is True
    assert body["verdict"]["title"] == "Inconclusive"
    assert body["verdict"]["category"] == "Inconclusive"
    assert body["risk"]["level"] == "Medium"


@pytest.mark.parametrize(
    "label, score, expected",
    [("phishing", 0.9, "Phishing"), ("legitimate", 0.05, "Legitimate")],
)
def test_api_keeps_model_verdicts_distinct_from_overall_risk(
    client, monkeypatch, label, score, expected,
):
    class FixedDetector:
        thresholds = {
            "classification_threshold": 0.5,
            "medium_threshold": 0.3,
            "high_threshold": 0.8,
        }

        def predict(self, message, subject=None):
            return Prediction(label, score, 0.5, uncertainty_margin=0.01)

    monkeypatch.setattr(api, "get_detector", lambda: FixedDetector())
    response = client.post("/api/analyse", json={
        "channel": "sms",
        "message": "A routine message without links or requests.",
    })

    assert response.status_code == 200
    body = response.json()
    assert body["verdict"]["category"] == expected
    assert body["risk"]["score"] != body["prediction"]["score"]
    assert body["prediction"]["score"] == score


# ---------- input validation ----------

@pytest.mark.parametrize("payload, words", [
    ({"channel": "email", "message": "   ", "subject": " "}, "text box is empty"),
    ({"channel": "sms", "message": "12345 !!! 678"}, "contains no words"),
    ({"channel": "sms", "message": "a" * 2001}, "too long"),
])
def test_bad_input_gets_a_helpful_422(client, toy_model_files, tmp_path, monkeypatch, payload, words):
    use_toy_model(monkeypatch, tmp_path, toy_model_files,
                  {"classification_threshold": 0.5, "medium_threshold": 0.3, "high_threshold": 0.8})
    response = client.post("/api/analyse", json=payload)
    assert response.status_code == 422
    assert words in response.json()["detail"]["message"]


def test_unknown_channel_is_rejected(client):
    assert client.post("/api/analyse", json={"channel": "fax", "message": "hi"}).status_code == 422


def test_missing_model_returns_instructions(client, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "MODEL_PATH", tmp_path / "missing.joblib")
    api.reset_detector()
    response = client.post("/api/analyse", json={"channel": "sms", "message": "hello there"})
    assert response.status_code == 503
    assert "train_model.py" in response.json()["detail"]["instructions"]
    assert client.get("/api/meta").status_code == 503


# ---------- verdict wording (regression tests from the threshold audit) ----------

def analyse_toy(client, monkeypatch, tmp_path, toy_model_files, thresholds):
    use_toy_model(monkeypatch, tmp_path, toy_model_files, thresholds)
    return client.post("/api/analyse", json={"channel": "sms", "message": CARD_MESSAGE}).json()


def test_verdict_when_indicators_raise_a_legitimate_result(client, toy_model_files, tmp_path, monkeypatch):
    score = toy_score(toy_model_files)
    body = analyse_toy(client, monkeypatch, tmp_path, toy_model_files, {
        "classification_threshold": score + 0.2, "medium_threshold": score + 0.1, "high_threshold": 0.999})
    assert body["verdict"]["title"] == "Suspicious"
    assert "detected evidence raised the risk level" in body["verdict"]["caption"]
    assert body["risk"]["level"] == "Medium" and body["risk"]["raised_by_indicators"]
    assert "borderline" not in body["verdict"]["caption"] + body["risk"]["explanation"]


def test_verdict_when_score_is_just_below_phishing_threshold(client, toy_model_files, tmp_path, monkeypatch):
    score = toy_score(toy_model_files)
    body = analyse_toy(client, monkeypatch, tmp_path, toy_model_files, {
        "classification_threshold": score + 0.01, "medium_threshold": score - 0.1, "high_threshold": 0.999})
    assert body["verdict"]["title"] == "Inconclusive"
    assert body["prediction"]["label"] == "legitimate"
    assert body["prediction"]["decision"] == "inconclusive"


def test_verdict_when_score_is_in_medium_band_far_from_threshold(client, toy_model_files, tmp_path, monkeypatch):
    score = toy_score(toy_model_files)
    body = analyse_toy(client, monkeypatch, tmp_path, toy_model_files, {
        "classification_threshold": score + 0.2, "medium_threshold": score - 0.01, "high_threshold": 0.999})
    assert body["verdict"]["title"] == "Suspicious"


def test_score_display_uses_four_truncated_decimals(client, toy_model_files, tmp_path, monkeypatch):
    score = toy_score(toy_model_files)
    body = analyse_toy(client, monkeypatch, tmp_path, toy_model_files, {
        "classification_threshold": 0.5, "medium_threshold": 0.3, "high_threshold": 0.8})
    assert body["prediction"]["score_display"] == f"{int(score * 10000) / 10000:.4f}"
