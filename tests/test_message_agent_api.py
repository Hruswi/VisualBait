import pytest
from fastapi.testclient import TestClient

import api
from experimental_integration.message_analysis_agent.agent import AgentInputError


@pytest.fixture
def client():
    api.reset_message_agent()
    yield TestClient(api.app)
    api.reset_message_agent()


def test_message_agent_metadata_exposes_frozen_threshold_without_loading_model(
    client, monkeypatch
):
    def unexpected_load():
        raise AssertionError("metadata must not load a model")

    monkeypatch.setattr(api, "get_message_agent", unexpected_load)
    response = client.get("/api/message-agent/meta")

    assert response.status_code == 200
    body = response.json()
    assert body["threshold"] == 0.1456
    assert body["limits"] == {"email": 20000, "sms": 2000, "subject": 500}
    assert len(body["examples"]) == 5


def test_message_agent_endpoint_returns_structured_result_without_artifact_path(
    client, monkeypatch
):
    class StubAgent:
        def analyze(self, message, channel, subject):
            assert (message, channel, subject) == ("Review this update", "email", "Update")
            return {
                "agent_name": "isolated-agent",
                "status": "analyzed",
                "classification": "legitimate",
                "phishing_score": 0.12,
                "threshold": 0.1456,
                "evidence": {"model": [], "context": [], "suspicious_phrases": []},
                "warnings": ["Verify unexpected requests independently."],
                "explanation": "Example explanation.",
                "model_information": {
                    "model": "linear_svm",
                    "artifact": "C:/private/models/candidate.joblib",
                },
            }

    monkeypatch.setattr(api, "get_message_agent", lambda: StubAgent())
    response = client.post(
        "/api/message-agent/analyse",
        json={"channel": "email", "subject": "Update", "message": "Review this update"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["classification"] == "legitimate"
    assert body["phishing_score"] == 0.12
    assert body["threshold"] == 0.1456
    assert body["evidence"]["model"] == []
    assert body["warnings"] == ["Verify unexpected requests independently."]
    assert body["explanation"] == "Example explanation."
    assert "artifact" not in body["model_information"]
    assert "C:/private" not in response.text


def test_message_agent_input_errors_return_validation_response(client, monkeypatch):
    class StubAgent:
        def analyze(self, message, channel, subject):
            raise AgentInputError("The SMS message exceeds 2000 characters.")

    monkeypatch.setattr(api, "get_message_agent", lambda: StubAgent())
    response = client.post(
        "/api/message-agent/analyse",
        json={"channel": "sms", "message": "hello"},
    )

    assert response.status_code == 422
    assert response.json()["detail"]["message"] == "The SMS message exceeds 2000 characters."


def test_message_agent_model_load_failure_is_reported_without_path_leak(
    client, monkeypatch
):
    def fail_to_load():
        raise FileNotFoundError("C:/private/models/candidate.joblib")

    monkeypatch.setattr(api, "IsolatedMessageAnalysisAgent", fail_to_load)
    response = client.post(
        "/api/message-agent/analyse",
        json={"channel": "sms", "message": "A message to analyze"},
    )

    assert response.status_code == 503
    assert "model is unavailable" in response.json()["detail"]["message"]
    assert "C:/private" not in response.text


def test_message_agent_rejects_invalid_channel(client):
    response = client.post(
        "/api/message-agent/analyse",
        json={"channel": "fax", "message": "A message"},
    )

    assert response.status_code == 422
