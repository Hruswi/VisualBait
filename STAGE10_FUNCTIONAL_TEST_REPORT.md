# VisualBait Stage 10 — Functional Test Report

## Results

| Verification | Environment | Result |
|---|---|---|
| Existing Stage 5 candidate + Stage 6 agent suites | Python 3.11.5, scikit-learn 1.9.0, joblib 1.5.3 | **66 passed** in 10.15 seconds. |
| Stage 9 combined production and experimental suites (historical report) | Python 3.11.5, scikit-learn 1.9.0, joblib 1.5.3 | **233 passed, 20 warnings**; warnings concern production artifacts saved with scikit-learn 1.9.1. |
| Stage 10 pinned-dependency smoke | Python 3.12.10, NumPy 2.5.4, scikit-learn 1.9.1, joblib 1.6.0 | Candidate and agent smoke passed with `InconsistentVersionWarning`: the candidate artifact was serialized under scikit-learn 1.9.0. |

The 66 passing cases are from the existing 50 test functions across Stage 5/6 modules, with
parameterized cases expanding the collected count. No tests were added or changed. The full
Stage 5/6 pytest suite was not run under Python 3.12 because pytest was not installed in the
isolated environment; no additional package installation was authorized.

## Stage 10 runtime smoke details

The exact candidate artifact loaded. The pipeline reported class order `[0, 1]`; candidate
prediction returned a finite score in `[0, 1]`; two identical inputs produced equal prediction
objects; the exposed threshold and agent result both used `0.1456`; the label agreed with the
threshold; and the agent response included `agent_name`, `status`, `classification`,
`phishing_score`, `threshold`, `evidence`, `warnings`, `explanation` and `model_information`.
Scikit-learn emitted warnings for the candidate's 1.9.0-serialized estimators during 1.9.1 load.
See the [compatibility report](./STAGE10_MODEL_COMPATIBILITY_REPORT.md).

Additional direct checks confirmed that a missing artifact raises `FileNotFoundError`, an invalid
channel raises `AgentInputError`, and whitespace-only SMS input raises `AgentInputError`. The actual
model smoke used constructed text, not a prepared dataset or new labeled benchmark.

## Covered functionality

Existing tests and source inspection cover threshold and class order, valid score range, model
loading, ordinary phishing-style/legitimate-style samples, email/SMS paths, adapter behavior,
preprocessing consistency, empty and invalid inputs, score threshold boundaries, structured
response, model errors, URL evidence and warnings, repeatability, and Stage 9 regressions including
subject-only email, combined email length, directional terms, and script/style masking.

## Remaining gaps

- No full test suite was run under the exact pinned Python 3.12 environment.
- No standalone corrupted-artifact regression test was run; deserialization failures are not
  silently replaced with a fallback, but exact corrupt-file exception behavior is not established
  here.
- No production API/frontend integration or consumer compatibility test was run.
- No newly labeled evaluation set was used. Metrics from Stage 4E and Stage 7 retain their existing
  benchmark/synthetic limitations.
- Edge coverage for all HTML visibility patterns, non-English languages, adversarial obfuscation,
  exact size boundaries, concurrent calls, and all malformed artifact variants is not exhaustive.

## Scope

This report records existing tests and narrow, constructed runtime checks only. It reports no new
accuracy, precision, recall, F1 or F2 estimate and no threshold/model tuning. No test or source file
was modified.
