"""PhishGuard AI FastAPI server for the interface and local analysis endpoints.

The browser interface uses /api/message-agent/* for the isolated Message Analysis Agent.
The existing production Logistic Regression endpoint remains at /api/analyse.
The server does not open links, call external services, or log message content.
"""

import json
import logging
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from experimental_integration.linear_svm_candidate.inference.predictor import (
    FROZEN_THRESHOLD,
)
from experimental_integration.message_analysis_agent.agent import (
    AgentInputError,
    IsolatedMessageAnalysisAgent,
)
from src import config
from src.analysis import CHANNEL_EMAIL, AnalysisResult, analyse_message
from src.phishing_detector import ModelNotFoundError, PhishingDetector
from src.risk_assessment import (
    REASON_INDICATORS,
    REASON_MEDIUM_BAND,
    format_score,
    format_threshold,
)

MAX_CHARS = {"email": 20000, "sms": 2000}
MAX_SUBJECT_CHARS = 500
logger = logging.getLogger(__name__)

app = FastAPI(title="PhishGuard AI", docs_url="/api/docs", redoc_url=None,
              openapi_url="/api/openapi.json")


class AnalyseRequest(BaseModel):
    channel: Literal["email", "sms"]
    message: str = Field(default="", max_length=MAX_CHARS["email"])
    subject: str | None = Field(default=None, max_length=MAX_SUBJECT_CHARS)


# ---------------------------------------------------------------- model loading
_detector: PhishingDetector | None = None


def get_detector() -> PhishingDetector:
    """Load the trained model once and reuse it for every request."""
    global _detector
    if _detector is None:
        try:
            _detector = PhishingDetector(config.MODEL_PATH, config.THRESHOLDS_PATH)
        except ModelNotFoundError as error:
            raise HTTPException(status_code=503, detail={
                "message": "The trained model was not found, so messages cannot be analysed yet.",
                "instructions": "Check the local model configuration and ensure the authorized model files are installed.",
            }) from error
        except Exception as error:  # e.g. a model saved with a different scikit-learn version
            raise HTTPException(status_code=503, detail={
                "message": "The model file exists but could not be loaded.",
                "instructions": "Re-create it with: python train_model.py "
                                "(using the versions in requirements.txt)",
            }) from error
    return _detector


def reset_detector():
    """Forget the loaded model (used by the tests)."""
    global _detector
    _detector = None


_message_agent: IsolatedMessageAnalysisAgent | None = None


def get_message_agent() -> IsolatedMessageAnalysisAgent:
    """Load the isolated candidate once; never fall back to the production classifier."""
    global _message_agent
    if _message_agent is None:
        try:
            _message_agent = IsolatedMessageAnalysisAgent()
        except Exception as error:
            logger.error(
                "Could not load the isolated Message Analysis Agent (%s)",
                type(error).__name__,
            )
            raise HTTPException(
                status_code=503,
                detail={
                    "message": (
                        "The Message Analysis Agent model is unavailable. "
                        "Check that the authorized local model artifact is installed."
                    )
                },
            ) from error
    return _message_agent


def reset_message_agent():
    """Forget the isolated agent (used by the tests)."""
    global _message_agent
    _message_agent = None


# ---------------------------------------------------------------- turning results into JSON
def verdict_for(result: AnalysisResult) -> dict:
    """The verdict headline and its caption, chosen by why the risk is what it is."""
    prediction, risk = result.prediction, result.risk
    if prediction.is_uncertain:
        return {
            "title": "Inconclusive",
            "category": risk.verdict,
            "caption": (
                "The model score is close to its classification threshold. Treat this result as "
                "uncertain and verify the request through an independent official channel."
            ),
        }
    if prediction.is_phishing:
        return {"title": "Potential phishing",
                "category": risk.verdict,
                "caption": "The classifier labelled this message as phishing."}
    if risk.verdict == "Suspicious":
        if risk.uncertainty_reason == REASON_MEDIUM_BAND:
            caption = "Not classified as phishing, but the model score and evidence warrant caution."
        elif risk.uncertainty_reason == REASON_INDICATORS:
            caption = "Not classified as phishing, but detected evidence raised the risk level."
        else:
            caption = "The combined evidence warrants caution; verify independently before acting."
        return {"title": "Suspicious", "category": risk.verdict, "caption": caption}
    return {"title": "Likely legitimate",
            "category": risk.verdict,
            "caption": "The classifier did not find enough evidence of phishing."}


def thresholds_json(detector: PhishingDetector) -> dict:
    t = detector.thresholds
    return {
        "classification": t["classification_threshold"],
        "medium": t["medium_threshold"],
        "high": t["high_threshold"],
        "display": {key: format_threshold(t[name]) for key, name in [
            ("classification", "classification_threshold"),
            ("medium", "medium_threshold"),
            ("high", "high_threshold"),
        ]},
        "classification_uncertainty_margin": detector.uncertainty_margin,
        "source": detector.thresholds_source,
    }


def result_json(result: AnalysisResult) -> dict:
    prediction, risk = result.prediction, result.risk
    return {
        "channel": result.channel,
        "verdict": verdict_for(result),
        "prediction": {
            "label": prediction.label,
            "is_phishing": prediction.is_phishing,
            "score": prediction.phishing_score,
            "score_display": format_score(prediction.phishing_score),
            "threshold": prediction.classification_threshold,
            "decision": prediction.decision,
            "is_uncertain": prediction.is_uncertain,
            "uncertainty_margin": prediction.uncertainty_margin,
        },
        "risk": {
            "level": risk.level,
            "model_level": risk.model_level,
            "score": risk.score,
            "score_max": 100,
            "verdict": risk.verdict,
            "raised_by_indicators": risk.raised_by_indicators,
            "situation": risk.situation,
            "uncertainty_reason": risk.uncertainty_reason,
            "explanation": risk.explanation,
            "recommendations": risk.recommendations,
            "evidence": [{
                "source": item.source,
                "category": item.category,
                "description": item.description,
                "evidence": item.evidence,
                "points": item.points,
            } for item in (risk.evidence or [])],
            "unavailable_evidence": risk.unavailable_evidence or [],
        },
        "context_indicators": [{
            "category": indicator.category,
            "description": indicator.description,
            "matched_text": indicator.matched_text,
            "start": indicator.start,
            "end": indicator.end,
        } for indicator in result.context_indicators],
        "phrases": [{
            "phrase": m.phrase,
            "matched_text": m.matched_text,
            "category": m.category,
            "description": m.description,
            "count": len(m.spans),
        } for m in result.phrase_matches],
        "urls": [{
            "url": r.url,
            "hostname": r.hostname,
            "scheme": r.scheme,
            "warnings": r.warnings,
            "warning_details": [{
                "code": warning.code,
                "description": warning.description,
                "evidence": warning.evidence,
            } for warning in r.warning_details],
            "security_notes": r.security_notes,
        } for r in result.url_reports],
        "segments": result.segments,
    }


def load_test_results() -> dict | None:
    if not config.EVALUATION_REPORT_PATH.exists():
        return None
    with open(config.EVALUATION_REPORT_PATH, encoding="utf-8") as file:
        test = json.load(file)["splits"]["test"]
    return {group: {k: m[k] for k in ("messages", "phishing_messages", "precision", "recall", "f1")}
            for group, m in test.items()}


# ---------------------------------------------------------------- endpoints
@app.get("/api/meta")
def meta():
    detector = get_detector()
    return {
        "thresholds": thresholds_json(detector),
        "trained_at": detector.thresholds.get("trained_at"),
        "test_results": load_test_results(),
        "examples": config.load_json(config.EXAMPLES_PATH)["examples"],
        "limits": {"email": MAX_CHARS["email"], "sms": MAX_CHARS["sms"], "subject": MAX_SUBJECT_CHARS},
    }


@app.post("/api/analyse")
def analyse(request: AnalyseRequest):
    detector = get_detector()
    subject = request.subject if request.channel == CHANNEL_EMAIL else None
    if len(request.message) > MAX_CHARS[request.channel]:
        raise HTTPException(status_code=422, detail={
            "message": f"The message is too long. The limit is {MAX_CHARS[request.channel]:,} "
                       f"characters for {request.channel.upper() if request.channel == 'sms' else 'an email'}."})
    full_text = f"{subject or ''} {request.message}"
    if not full_text.strip():
        raise HTTPException(status_code=422, detail={
            "message": "Please paste a message to analyse. The text box is empty."})
    if not any(char.isalpha() for char in full_text):
        raise HTTPException(status_code=422, detail={
            "message": "The message contains no words. Please paste the actual text of the email or SMS."})
    try:
        result = analyse_message(detector, request.channel, request.message, subject)
    except ValueError as error:
        raise HTTPException(status_code=422, detail={"message": str(error)}) from error
    return result_json(result)


@app.get("/api/message-agent/meta")
def message_agent_meta():
    return {
        "threshold": FROZEN_THRESHOLD,
        "limits": {
            "email": MAX_CHARS["email"],
            "sms": MAX_CHARS["sms"],
            "subject": MAX_SUBJECT_CHARS,
        },
        "examples": config.load_json(config.EXAMPLES_PATH)["examples"],
    }


@app.post("/api/message-agent/analyse")
def analyse_with_message_agent(request: AnalyseRequest):
    agent = get_message_agent()
    try:
        result = agent.analyze(
            request.message,
            channel=request.channel,
            subject=request.subject,
        )
    except AgentInputError as error:
        raise HTTPException(status_code=422, detail={"message": str(error)}) from error
    except Exception as error:
        logger.error(
            "Message Analysis Agent inference failed (%s)",
            type(error).__name__,
        )
        raise HTTPException(
            status_code=503,
            detail={"message": "Message Analysis Agent analysis is unavailable."},
        ) from error

    model_information = dict(result["model_information"])
    model_information.pop("artifact", None)
    result["model_information"] = model_information
    return result


# ---------------------------------------------------------------- the interface
if config.WEB_DIST_DIR.exists():
    app.mount("/", StaticFiles(directory=config.WEB_DIST_DIR, html=True), name="web")
else:
    @app.get("/", response_class=HTMLResponse)
    def interface_not_built():
        return ("<h1>PhishGuard AI</h1><p>The interface has not been built yet. In the project "
                "folder run:</p><pre>cd web\nnpm install\nnpm run build</pre><p>then restart this server. "
                "The API is already running at <code>/api/meta</code>.</p>")
