# Linear SVM Candidate Model

- Source artifact: `models/experiments/stage4d_20261129/linear_svm.joblib`
- Artifact type: scikit-learn `Pipeline`
- Frozen threshold: `0.1456`
- Binary classes: `0` = legitimate, `1` = phishing
- Random seed: `42`

## Pipeline

- `TfidfVectorizer`
- `preprocessor`: `src.preprocessing.clean_text`
- N-grams: unigrams and bigrams
- `min_df`: `2`
- `max_df`: `0.95`
- `sublinear_tf`: `true`
- `max_features`: `50000`
- `CalibratedClassifierCV`
- Base estimator: `LinearSVC(C=10.0, class_weight=balanced, max_iter=5000, random_state=42)`
- Calibration: sigmoid, 3-fold cross-validation

The candidate loads this artifact directly. It does not copy, retrain, replace or modify the artifact.
