from .predictor import LinearSVMCandidate


class LinearSVMCandidateAdapter:
    """Future adapter only; not registered by the production API."""

    def __init__(self, candidate: LinearSVMCandidate | None = None) -> None:
        self.candidate = candidate or LinearSVMCandidate()

    def analyse(self, channel: str, message: str, subject: str | None = None) -> dict:
        if channel not in ("email", "sms"):
            raise ValueError("channel must be 'email' or 'sms'")
        if channel == "sms":
            subject = None

        prediction = self.candidate.predict(message, subject=subject)
        return {
            "classifier": "linear_svm",
            "channel": channel,
            "label": prediction.label,
            "is_phishing": prediction.is_phishing,
            "phishing_score": prediction.phishing_score,
            "threshold": prediction.threshold,
            "supporting_terms": list(prediction.supporting_terms),
            "opposing_terms": list(prediction.opposing_terms),
        }
