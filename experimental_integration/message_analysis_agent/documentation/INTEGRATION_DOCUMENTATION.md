# Isolated Agent Integration

## Public Candidate Interface

```python
agent = IsolatedMessageAnalysisAgent()
result = agent.analyze(message, channel="sms", subject=None)
```

The candidate artifact must be present at
`models/experiments/stage4d_20261129/linear_svm.joblib`. The agent does not download the artifact
or fall back to another classifier.

## Input contract

- `channel` is exactly `sms` or `email`.
- `message` is a string. SMS body length is at most 2,000 characters.
- Email body length is at most 20,000 characters; `subject` is optional and at most 500 characters.
- The combined, normalized email subject and body must also be at most 20,000 characters.
- Subject-only email is valid. An empty SMS or an email with no visible text after preprocessing is rejected.
- SMS subjects are ignored after type/length validation.
- Invalid channels, types and size limits raise `AgentInputError`. Candidate/model failures propagate;
  there is no silent fallback.

## Response

The response contains:

- `agent_name`
- `status`
- `classification`
- `phishing_score`
- `threshold`
- `evidence`
- `warnings`
- `explanation`
- `model_information`

## Evidence Structure

`evidence.model` contains weighted terms associated with phishing or legitimate text.
Positive-sign feature contributions are supporting terms; negative-sign contributions are opposing
terms. Zero contributions are omitted. These terms explain linear feature direction, not calibrated
probability components or intent.

`evidence.context` contains matched social-engineering patterns.

`evidence.suspicious_phrases` contains configured phrase matches.

`evidence.url` contains structural URL warning details.

`evidence.url_warnings` contains URL-level warnings.

`evidence.extracted_urls` lists actual URL strings found in the message, their
scheme, and scheme-specific security notes. A URL may be extracted without
structural warnings; a word such as "link" by itself is not an extracted URL.

The existing evidence keys remain available. `warnings` calls out model and
heuristic disagreement, explicitly reports when no context, phrase, or URL
structure indicators were found, and only includes HTTP/HTTPS security notes
when an actual URL with that scheme was extracted.

## Safe Interpretation

- HTTPS is not described as proof of trustworthiness.
- HTTP alone is not described as proof of phishing.
- SVM terms are evidence, not proof of intent.
- Heuristic matches are warnings, not proof of malicious intent.
- A score within `0.05` of the threshold produces a caution warning.
- `phishing_score` is the calibrated model score used with the frozen threshold,
  not a guaranteed probability or the complete risk score for a message.
- Aggregate model metrics retain their provenance and are explicitly identified
  as not current-message evidence or guaranteed email-only performance.
- The model-selection rationale remains unresolved. The Stage 4E held-out test is explicitly not
  claimed as a selection source.
- HTML script/style content is masked before model and heuristic analysis. URL extraction is local
  and structural; URLs are not opened or resolved.
- Message content is processed locally by this component. Callers must still protect the response,
  which can include matched text and complete extracted URLs.

## Evaluation and compatibility limits

There is no independent real-world email evaluation. Stage 4E results are from the existing,
source-confounded benchmark; Stage 7 examples are synthetic diagnostics. Do not present these as
general email accuracy.

The declared project runtime is Python 3.12 with scikit-learn 1.9.1 and joblib 1.6.0. Stage 9 tests
were run here under Python 3.11.5, scikit-learn 1.9.0 and joblib 1.5.3. Compatibility with the
declared versions remains unverified. The experimental artifact is excluded from Git pending rights
review.

## Tests

From the project root:

```powershell
python -m pytest -q experimental_integration/linear_svm_candidate/tests experimental_integration/message_analysis_agent/tests
```

## Local FastAPI contract

The existing FastAPI application exposes the isolated agent without changing the production
`/api/analyse` route:

- `GET /api/message-agent/meta` returns the frozen threshold, input limits and demonstration examples.
- `POST /api/message-agent/analyse` accepts JSON with `channel` (`email` or `sms`), `message`,
  and optional `subject`; it returns the agent's classification, score, threshold, evidence,
  warnings and explanation.
- Invalid input returns HTTP 422. A missing or unloadable candidate returns HTTP 503; there is no
  fallback classifier. The response omits the local model artifact path.

Run Uvicorn bound to `127.0.0.1` for local-only use. Message content is processed locally and is
not sent to an external service. URL extraction is structural only; links are not opened or
resolved.
