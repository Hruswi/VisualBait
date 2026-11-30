# Stage 5 Completion Summary

Stage 5 created an isolated Linear SVM integration candidate.

## Created

- Candidate package at `experimental_integration/linear_svm_candidate`
- Model documentation
- Exact-artifact inference predictor
- Future integration adapter
- Isolated automated tests
- Compatibility documentation
- Protection report
- Test results report

## Selected Configuration

- Artifact: `models/experiments/stage4d_20261129/linear_svm.joblib`
- Threshold: `0.1456`
- Training-time TF-IDF preprocessing preserved by the saved pipeline
- Calibrated sigmoid probabilities exposed by the candidate
- No retraining or threshold tuning

## Verified

- Artifact loading
- Legitimate and phishing-style unseen examples
- Empty and invalid input handling
- HTML preprocessing consistency
- Threshold boundary behavior
- Future adapter behavior
- No held-out test-dataset reuse
- 18 passing isolated tests
- All selected protected hashes unchanged

## Left Unchanged

- Production classifier
- Production thresholds
- Prepared datasets
- Dataset splits
- Existing source files
- Existing experimental artifacts
- API route
- Risk Engine
- Frontend

The candidate is not activated and cannot silently fall back to another classifier.
