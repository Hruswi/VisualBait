# VisualBait Stage 10 — Security and Privacy Report

## Scope and conclusion

Read-only review of the isolated Message Analysis Agent, Stage 5 predictor/adapter, preprocessing,
evidence collection, URL analyzer, relevant production API boundary and frontend contract. Search
of the isolated candidate/agent and shared `src` Python modules found no use of HTTP clients,
`urlopen`, sockets, subprocess execution, or logging/printing of message content. URL handling is
local parsing and structural inspection. This is a code-path review, not a network-capture or
penetration test.

**No external transmission, link resolution, URL download, attachment execution, or agent-side
message logging was observed in the inspected implementation.** This does not prove that downstream
callers, deployment infrastructure, analytics, or future integration are safe.

## Verified behavior

- The agent calls local preprocessing and the local serialized candidate model.
- URL extraction and `urlsplit`/related parsing inspect strings only. URLs are not opened or
  resolved. HTTPS is described as encrypted transport, not trust; HTTP alone is not described as
  proof of phishing.
- No attachment parser or executor exists in the inspected agent path.
- The agent itself does not emit message content to logs or external services.
- It propagates model-loading and inference failures; no silent production-classifier fallback was
  observed.
- `api.py` remains the separate production application and does not import/register this candidate
  agent. The existing frontend sends entered content to the same-origin `/api/analyse` endpoint
  using browser `fetch`; that is the existing production path, not the experimental agent path.
  What happens after a deployment receives such requests must be assessed for that deployment.
  This API/UI boundary is not evidence that the experimental agent has been integrated or tested.

## Risks and required controls

1. **Model deserialization:** `joblib.load` loads a pickle-based artifact. Loading an untrusted or
   tampered artifact can execute code. Load only the reviewed local artifact, verify its digest and
   origin before use, and never permit user-controlled artifact paths. The artifact version warning
   is separately documented in the compatibility report.
2. **Sensitive response content:** `evidence.context` and phrase matches can include exact matched
   text; URL evidence/warnings can include full URLs and query strings. Email content may contain
   PII, credentials, OTPs, financial identifiers or confidential business information. Keep result
   objects out of ordinary logs, telemetry and tickets; minimize retention and access; redact before
   any authorized evaluation or sharing.
3. **Misleading classifications:** the model can produce false positives and false negatives. The
   score is not a guaranteed probability or complete risk score. Model-weight terms are directional
   feature evidence, not proof of intent. Heuristic signals are not proof either. Users must verify
   requests independently.
4. **Metrics in responses:** `model_information.test_metrics` contains aggregate historical
   metrics. The accompanying note warns that they are not current-message evidence or guaranteed
   email-only performance, but consumer UI should preserve that context and must not present them as
   a guarantee.
5. **HTML limits:** script/style blocks are masked, but the implementation is not a browser-grade
   HTML visibility or sanitization engine. Other hidden markup, comments, CSS hiding, malformed
   constructs, and encoded content may not be interpreted like a browser. Treat results as
   text-analysis indicators, not safe rendering or complete HTML inspection.
6. **Operational boundary:** current local-only behavior must be re-reviewed if an API, analytics,
   storage, URL reputation service, or frontend is later added. Define access control, transport,
   retention, deletion, incident response and data minimization before handling live user messages.

## No broad security assurance

No adversarial security testing, dependency vulnerability scan, concurrency/load test, cloud
deployment review, privacy impact assessment, legal review, attachment analysis, sender
authentication, or recipient/delivery testing was conducted. No dataset records were inspected.
This report is not a certification, legal opinion, or claim that phishing detection is reliable.

## Protection

No source code, model, threshold, data, API, frontend, or dependency manifest was modified.
