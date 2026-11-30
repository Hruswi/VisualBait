# Dependency Compatibility Report

## Runtime

- Python: `3.11.5`
- scikit-learn runtime: `1.9.0`
- joblib runtime: `1.5.3`

## Project Declaration

- scikit-learn: `1.9.1`
- joblib: `1.6.0`

## Result

The selected model artifact loaded successfully and predicted consistently under scikit-learn `1.9.0` and joblib `1.5.3`.

Direct loading and compatibility under the project's declared scikit-learn `1.9.1` and joblib `1.6.0` versions could not be established in this environment. No package installation, upgrade or downgrade was performed.

The candidate has no dependency fallback. If loading fails, it raises an exception instead of substituting another classifier.
