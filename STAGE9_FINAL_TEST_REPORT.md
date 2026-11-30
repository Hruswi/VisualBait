# Stage 9 Final Test Report

## Environment

- Python: `3.11.5`
- scikit-learn: `1.9.0`
- joblib: `1.5.3`
- Declared project versions: Python `3.12`, scikit-learn `1.9.1`, joblib `1.6.0`
- No packages were installed, upgraded, or downgraded.

## Test runs

The final combined run was:

```powershell
python -m pytest -q tests experimental_integration/linear_svm_candidate/tests experimental_integration/message_analysis_agent/tests
```

Result: **233 passed, 20 warnings**.

The requested separate runs were also performed:

| Suite | Command | Result |
|---|---|---:|
| Stage 5 candidate + Stage 6 agent | `python -m pytest -q experimental_integration/linear_svm_candidate/tests experimental_integration/message_analysis_agent/tests` | 66 passed |
| Production Python tests | `python -m pytest -q tests` | 167 passed, 20 warnings |
| Production + experimental combined | command above | 233 passed, 20 warnings |

The 16 Stage 9 regression cases cover signed evidence (including zero and tied weights), threshold
rejection/immutability and prediction-contract enforcement, subject-only email, combined email
limits, empty SMS, hidden and malformed HTML, retained HTML `href` URLs, and visible-text evidence.
The Stage 6 suite also exercises structured responses, repeated inference, URL cautions and
model-loading/inference error propagation.

## Warnings and compatibility limits

All 20 warnings occurred in production tests loading the existing production model: scikit-learn
reported that `TfidfTransformer`, `TfidfVectorizer`, `LogisticRegression`, and `Pipeline` were
saved with version `1.9.1` and loaded under `1.9.0`. Tests passed, but this is not proof of
compatibility under the project's declared versions. No warning was suppressed and no dependency
was changed.

Pylance file syntax checks reported no syntax errors in the modified Python files. Pylance's analysis
environment separately reported unresolved `joblib`, `numpy`, and `scipy.sparse` imports; the
terminal Python runtime imported them successfully and all test suites ran. No package installation
was performed to alter the editor environment.

## Interpretation

These are software tests, not new model-performance evaluation. No new labelled evaluation set,
held-out test comparison, model tuning, threshold change, or training was performed. Existing
Stage 4E metrics remain source-confounded for email; Stage 7 examples remain synthetic and small.
There is no independent real-world email evaluation.

See the [implementation report](./STAGE9_FINAL_IMPLEMENTATION_REPORT.md) and
[protection report](./STAGE9_FINAL_PROTECTION_REPORT.md).
