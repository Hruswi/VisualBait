# Linear SVM Isolated Integration Candidate

## Status

This candidate is isolated and not connected to the production API or inference route.

## Artifact

The candidate loads:

`models/experiments/stage4d_20261129/linear_svm.joblib`

It does not copy or modify that artifact. The artifact contains the exact TF-IDF and calibrated Linear SVM pipeline selected during Stage 4D.

## Preprocessing

The candidate reuses `src.preprocessing.clean_text`, which is also embedded in the saved pipeline. Email subject and body are combined through the existing `combine_email_text` behavior. Empty or non-string input raises a validation error.

## Threshold

The candidate uses the frozen validation-selected threshold `0.1456`.

Classification is exactly:

`phishing` if calibrated score >= 0.1456
`legitimate` otherwise

The candidate never re-tunes this threshold.

## Adapter

`inference/adapter.py` exposes a future integration shape:

`analyse(channel, message, subject=None)`

It rejects unknown channels and removes SMS subjects. It is not imported or registered by `api.py`.

## Supporting Evidence

The candidate exposes the highest positive and negative weighted features present in the message. These are Linear SVM coefficient contributions, not a causal explanation or calibrated confidence statement.

## Dependency Limit

The candidate was loaded under the runtime available at execution, scikit-learn `1.9.0`. The project declares `1.9.1`. Direct compatibility with `1.9.1` was not established and no package changes were made.
