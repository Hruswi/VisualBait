# Stage 7 Comprehensive Validation Report

**Status:** Validation complete; implementation unchanged.

## Scope

Stage 7 independently inspected the isolated Stage 6 Message Analysis Agent, Stage 5 Linear SVM candidate, preprocessing, evidence modules, tests, architecture, and model configuration. It did not use the held-out test split for tuning or independent evaluation.

## Environment

- Project: `PhishGuard-AI-main`
- Candidate artifact: `models/experiments/stage4d_20261129/linear_svm.joblib`
- Frozen threshold: `0.1456`
- Automated suite: **38 passed**
- Independent synthetic labeled set: SMS 20 (10 legitimate, 10 phishing); email 20 (10 legitimate, 10 phishing)

## Results

### Automated validation

- Stage 6 agent tests: 20 passed.
- Stage 5 plus Stage 6 combined suite: 38 passed.
- Repeated inference was identical.
- Threshold remained `0.1456`.
- Missing candidate artifact raised `FileNotFoundError`; no fallback occurred.
- Invalid channel, input type, empty input, excessive length, subject length, and missing subject handling were verified.

### Independent functional and evidence behavior

The agent returned the documented structured response for SMS and email inputs, including model evidence, heuristic evidence, warnings, explanation, and model information. Supporting terms and opposing terms were present where the pipeline found features. Context, suspicious phrases, and URL findings were separated by source.

The caution and explanation text distinguishes model classification from intent or sender identity. Weighted terms are described as associated terms, not proof. The generic warning says HTTPS does not establish trust and HTTP alone does not prove phishing.

### Synthetic metrics

| Channel | N | Legitimate | Phishing | Accuracy | Precision | Recall | F1 | F2 | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SMS | 20 | 10 | 10 | 0.9000 | 0.8333 | 1.0000 | 0.9091 | 0.9615 | 2 | 0 |
| Email | 20 | 10 | 10 | 0.6500 | 0.6000 | 0.9000 | 0.7200 | 0.8182 | 6 | 1 |

Confusion matrices use rows for actual and columns for predicted:

- SMS: `[[8 legitimate-TN, 2 legitimate-FP], [0 phishing-FN, 10 phishing-TP]]`
- Email: `[[4 legitimate-TN, 6 legitimate-FP], [1 phishing-FN, 9 phishing-TP]]`

These are small synthetic author-labelled results, not real-world accuracy estimates.

### Robustness findings

- Legitimate text containing phishing vocabulary was misclassified: “Please update the account and password policies for our organization.”
- A security-awareness statement containing scam-related vocabulary was misclassified.
- Mixed case, Unicode/multilingual-looking text, obfuscated text, malformed HTML, HTTP, and HTTPS examples did not crash the agent.
- Obfuscated text produced a near-threshold caution.
- Malformed HTML was processed and classified, although it is not reliable evidence of phishing.
- Empty, whitespace-only, invalid-channel, non-string, and excessive-length inputs were rejected with explicit errors.
- Missing email subject was accepted and processed.

These findings indicate classifier/robustness limitations but do not establish that individual heuristic findings prove malicious intent.

## Protection

The Stage 7 before/after protected-file SHA-256 comparison covered 57 files. There were no changed, missing, or added protected files. The combined suite was rerun after the before manifest.

## Failure and limitation statement

No crash or silent model fallback was found. Independent synthetic email performance was weaker, especially for false positives. The synthetic set is intentionally small and manually prepared, and it must not be treated as a real-world benchmark. No threshold tuning, retraining, production replacement, API modification, or implementation change occurred.
