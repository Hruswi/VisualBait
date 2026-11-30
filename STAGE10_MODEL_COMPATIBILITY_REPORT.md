# VisualBait Stage 10 — Model Compatibility Report

## Summary

**Narrow Python 3.12 smoke test: PASS WITH VERSION WARNING. Clean pinned-version compatibility:
NOT VERIFIED.** The declared environment can import the project, load the actual candidate model,
and produce a valid repeatable prediction. Scikit-learn warns that the artifact was serialized
under 1.9.0, while the declared environment uses 1.9.1. This warning is material and must not be
silenced or described as resolved.

## Declared and tested environments

| Environment | Python | NumPy | scikit-learn | joblib | Result |
|---|---:|---:|---:|---:|---|
| Project declaration | 3.12 | 2.5.4 | 1.9.1 | 1.6.0 | Versions from `requirements.txt`; Python patch version is not pinned there. |
| Stage 9 test environment | 3.11.5 | Not recorded in Stage 9 report | 1.9.0 | 1.5.3 | 233 combined tests passed, with 20 warnings from the production artifact saved using 1.9.1. |
| Stage 10 isolated smoke environment | 3.12.10 | 2.5.4 | 1.9.1 | 1.6.0 | Candidate load and prediction succeeded, with warnings that candidate estimators were saved using 1.9.0. |

The isolated environment was created outside the project after explicit user approval. Direct
requirements were installed there with their transitive dependencies; no project dependency
manifest or environment was modified. Installed transitive versions observed were SciPy 1.18.1,
Narwhals 2.29.0, threadpoolctl 3.8.0, and cloudpickle 3.1.3.

The Windows runtime available for this check was Python 3.12.10. The newer 3.12.16 release was
available as source-only rather than a Windows installer at verification time, so this check does
not certify the latest Python 3.12 patch level.

## Actual artifact checks

The tested file was
`models/experiments/stage4d_20261129/linear_svm.joblib` (3,148,577 bytes). Under Python 3.12.10,
scikit-learn 1.9.1, and joblib 1.6.0:

- The artifact loaded as a named pipeline and exposed `predict_proba`.
- Binary class order was `[0, 1]`.
- Prediction returned a finite score in `[0, 1]`, a valid label, and the frozen `0.1456` threshold.
- A repeated prediction for the same constructed message returned an identical prediction object.
- The agent returned the expected structured response keys and a classification matching the score
  at `0.1456`.
- Missing artifact handling raised `FileNotFoundError`.

The output included `InconsistentVersionWarning` for `TfidfTransformer`, `TfidfVectorizer`,
`LinearSVC`, sigmoid calibration, `CalibratedClassifierCV`, and `Pipeline`, stating that the
serialized version was 1.9.0 while runtime was 1.9.1. Successful execution does not guarantee
semantic equivalence or support across versions.

## Interpretation and release impact

The model-level serialization metadata contradicts an assumption that merely installing declared
versions proves the artifact was created with those versions. Conversely, the warning does not by
itself prove inference is wrong. The appropriate conclusion is **successful narrow smoke test with
artifact-version mismatch unresolved**.

Before any compatibility or reproducibility claim:

1. Reconstruct the artifact build provenance from contemporaneous records without changing the
   existing artifact.
2. Decide, with explicit approval, whether to validate the existing artifact under its recorded
   version, or reproduce/rebuild the candidate from approved training inputs using the declared
   environment. Rebuilding would be a separate model-changing action and is not authorized here.
3. Record an exact dependency lock/environment, artifact SHA-256, runtime and clean loading/test
   output. Do not suppress version warnings.
4. Run the existing isolated tests under the exact supported runtime after any separately approved
   compatibility resolution.

`joblib`/pickle artifacts should only be loaded from a trusted source: deserialization of an
untrusted or tampered artifact can execute code. Verify integrity before loading and do not accept
user-supplied model paths in a future service.

## Protection

The model artifact, `requirements.txt`, source code, threshold, and existing project environment
were not modified. The Python 3.12 environment and installed packages are outside the project.
The numeric threshold remained `0.1456`.
