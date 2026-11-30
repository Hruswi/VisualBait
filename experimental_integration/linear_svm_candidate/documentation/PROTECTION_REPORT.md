# Stage 5 Protection Report

Before and after SHA-256 hashes matched for:

- `models/phishguard_pipeline.joblib`
- `models/thresholds.json`
- `data/processed/all_labelled.csv`
- `data/processed/training_data.csv`
- `data/processed/train_set.csv`
- `data/processed/validation_set.csv`
- `data/processed/test_set.csv`
- All four Stage 4D experimental model artifacts
- `api.py`
- `train_model.py`
- `evaluate_model.py`
- `prepare_data.py`
- Existing production source modules, including `src/phishing_detector.py`, `src/analysis.py`, `src/preprocessing.py`, `src/risk_assessment.py`, and `src/config.py`

The selected Linear SVM artifact remained unchanged:

- SHA-256: `9B1C27A67F834E611CEE06156DFD2B5F0CAB5D81517C2D505444D4AC7CD55E50`
- Size: `3148577` bytes

No protected file failed the before/after comparison.
