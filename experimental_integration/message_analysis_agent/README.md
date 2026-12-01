# Isolated Message Analysis Agent

This is the experimental Stage 6 Message Analysis Agent with Stage 9 validation fixes. The existing
local FastAPI application exposes it through separate Message Analysis Agent endpoints and the
browser interface uses those endpoints. It does not replace the production Logistic Regression
classifier or its existing API endpoint.

## Model and threshold

- Candidate: calibrated Linear SVM pipeline at
  `models/experiments/stage4d_20261129/linear_svm.joblib`
- Frozen classification threshold: `0.1456`
- The threshold cannot be overridden through the candidate constructor or mutated on the candidate.
- Missing/corrupt model errors propagate; the agent has no silent classifier fallback.
- The candidate artifact is excluded from Git while model/data redistribution rights remain
  unresolved. Do not publish it directly, through Git LFS, or through another channel without
  documented rights approval.
- The default artifact location is resolved relative to the project root. If an authorized
  artifact is stored elsewhere, a trusted local developer can supply its path when constructing
  `LinearSVMCandidate`. This path is not a service/user input and no download mechanism is provided.

Example using a locally controlled, previously authorized artifact:

```python
from pathlib import Path

from experimental_integration.linear_svm_candidate.inference.adapter import (
    LinearSVMCandidateAdapter,
)
from experimental_integration.linear_svm_candidate.inference.predictor import (
    LinearSVMCandidate,
)
from experimental_integration.message_analysis_agent.agent import (
    IsolatedMessageAnalysisAgent,
)

trusted_artifact = Path(r"D:\authorized-models\linear_svm.joblib")
candidate = LinearSVMCandidate(model_path=trusted_artifact)
agent = IsolatedMessageAnalysisAgent(
    adapter=LinearSVMCandidateAdapter(candidate=candidate)
)
sms_result = agent.analyze("Your package is ready for collection.", channel="sms")
email_result = agent.analyze(
    "Please review the meeting notes.",
    channel="email",
    subject="Meeting follow-up",
)
```

Only load an artifact from a trusted source after verifying its provenance and integrity.
`joblib` uses pickle-based deserialization; never pass an untrusted user's path or an untrusted
artifact to the loader. Missing or invalid artifacts fail explicitly; there is no fallback.

## Input contract

```python
agent.analyze(message, channel="email", subject=None)
```

- `channel`: `email` or `sms`.
- `message`: a string. SMS body limit is 2,000 characters; email body limit is 20,000.
- Email `subject`: optional string, at most 500 characters.
- The normalized combined email subject and body may not exceed 20,000 characters.
- Subject-only email is supported. Empty SMS, empty email, and content with no visible text after
  preprocessing are rejected.
- An SMS subject is ignored after input type and subject-length validation.
- Script/style content is masked before classifier and heuristic analysis; a recognized opening
  script/style tag without a closing tag is masked through end-of-input. URL extraction remains
  local and does not request the URL.

Invalid caller input raises `AgentInputError`. Candidate loading, inference, and invalid prediction
errors are surfaced; there is no heuristic or production-model fallback.

## Response and evidence

`analyze` returns a dictionary with `agent_name`, `status`, `classification`, `phishing_score`,
`threshold`, `evidence`, `warnings`, `explanation`, and `model_information`.

- `evidence.model` separates signed SVM feature terms from heuristic evidence. Positive contributions
  are supporting terms, negative contributions are opposing terms, and zero contributions are
  omitted. Weighted terms are not proof of malicious intent and do not decompose the calibrated score.
- `evidence.context` and `evidence.suspicious_phrases` describe configured heuristic matches.
- `evidence.extracted_urls` lists URLs found in message text/HTML attributes; `evidence.url` and
  `evidence.url_warnings` describe structural observations only.
- HTTPS is not proof of trustworthiness. HTTP alone is not proof of phishing. URLs are never opened,
  resolved, or sent to external services.
- Model and heuristic disagreement is reported rather than silently reconciled.
- Scores are not guaranteed probabilities or complete risk scores. The agent does not verify sender
  identity, headers, attachments, or destination reputation.
- Responses can include message excerpts and full URLs; callers should protect them as sensitive.

## Evaluation status

There is no independent real-world email evaluation. Stage 4E is an existing benchmark with email
source confounding; Stage 7 examples are small, synthetic diagnostics. They must not be presented as
general or email-only accuracy.

Stage 5 records the isolated candidate, but the available records do not resolve why Linear SVM was
chosen over the Stage 4D validation F2 leader. The Stage 4E held-out test was not used for model
selection; the response metadata calls out the unresolved rationale.

The Stage 7 synthetic diagnostic set contains 20 SMS and 20 email examples (10 per class in each
channel). Email results were accuracy 0.65, precision 0.60, recall 0.90, F1 0.72, F2 0.8182,
with 6 false positives and 1 false negative. These small synthetic results are not real-world
accuracy. There is no independent real-world email validation. The Stage 4E email benchmark is
source-confounded and must not be presented as a new independent evaluation.

The project declares Python 3.12, scikit-learn 1.9.1 and joblib 1.6.0. Stage 9 tests ran under
Python 3.11.5, scikit-learn 1.9.0 and joblib 1.5.3. A Stage 10 smoke test under Python 3.12.10,
scikit-learn 1.9.1 and joblib 1.6.0 loaded the candidate, returned a valid prediction, and produced
a stable repeated result. Scikit-learn emitted `InconsistentVersionWarning` because the artifact
records scikit-learn 1.9.0. This verifies a narrow runtime smoke path, not clean artifact/runtime
compatibility; investigate and resolve the artifact version provenance before release or broader
compatibility claims. The Stage 10 Python 3.12 environment was isolated outside the project.

## Run the isolated tests

From the project root:

```powershell
python -m pytest -q experimental_integration/linear_svm_candidate/tests experimental_integration/message_analysis_agent/tests
```

The candidate artifact is required for tests that load the real model. The raw datasets are not
needed at inference time and are not included in this directory.

## Local API and interface

The local FastAPI endpoints are `GET /api/message-agent/meta` and
`POST /api/message-agent/analyse`. The analysis request accepts `channel` (`email` or `sms`),
`message`, and optional `subject`. The response follows the agent's structured response contract;
the API omits the local artifact filesystem path. Start Uvicorn bound to `127.0.0.1` as described
in the root README. The production `/api/analyse` endpoint remains separate and unchanged.

## Documentation

- [Architecture](./documentation/ARCHITECTURE.md)
- [Integration contract](./documentation/INTEGRATION_DOCUMENTATION.md)
- Stage 9 [implementation report](../../STAGE9_FINAL_IMPLEMENTATION_REPORT.md),
  [test report](../../STAGE9_FINAL_TEST_REPORT.md),
  [protection report](../../STAGE9_FINAL_PROTECTION_REPORT.md), and
  [GitHub-readiness report](../../STAGE9_GITHUB_READINESS_REPORT.md).
- Stage 10 [compatibility report](../../STAGE10_MODEL_COMPATIBILITY_REPORT.md),
  [technical completion report](../../STAGE10_TECHNICAL_COMPLETION_REPORT.md), and
  [final status](../../STAGE10_FINAL_STATUS.md).
- The wider six-agent VisualBait system is not complete: five other planned agents are not
  implemented in this project, and their names/specifications are not documented here.
