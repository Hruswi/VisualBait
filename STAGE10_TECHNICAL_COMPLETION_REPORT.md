# VisualBait Stage 10 — Technical Completion Report

## Executive status

**Stage 10 audit and documentation: complete. Agent technical completion: not established.**
The isolated agent loads and produces a structured result in a narrow Python 3.12 smoke test, and
the existing Stage 5/6 test suites pass under the Stage 9 Python 3.11 environment. A version
warning from the candidate artifact, unresolved model-selection provenance, lack of independent
real-world email evaluation, and release-rights questions remain open.

No source, test, model, threshold, data, API, or frontend implementation was changed. The two
README updates record Stage 10 compatibility findings and link to this report set.

## Scope and evidence

Reviewed actual Stage 5/6 source, candidate/model paths, existing Stage 4–9 records, Stage 8B
permission/provenance reports, relevant production API and frontend interfaces, requirements, and
the isolated test suites. Verified the pinned dependency versions in an external Python 3.12
environment, loaded the actual candidate artifact, checked class order, frozen threshold, output
shape and repeatability, and ran the existing Stage 5/6 tests. No data corpus was used for new
evaluation.

### Key execution results

- Python 3.12.10 / NumPy 2.5.4 / scikit-learn 1.9.1 / joblib 1.6.0: candidate artifact load and
  prediction succeeded; the agent returned all expected top-level fields, class order was `[0, 1]`,
  the threshold was `0.1456`, and repeated candidate prediction was identical.
- The candidate artifact emitted `InconsistentVersionWarning` for its serialized scikit-learn
  components: it records version **1.9.0**, while the declared/runtime version tested was **1.9.1**.
  Functional execution succeeded, but clean compatibility is not verified.
- Existing candidate plus agent tests: **66 passed** under Python 3.11.5 / scikit-learn 1.9.0 /
  joblib 1.5.3. This does not substitute for a complete test run under the pinned environment.
- Missing model path raised `FileNotFoundError`; invalid channel and whitespace-only SMS produced
  explicit `AgentInputError`s. No silent classifier fallback was observed.

## What is technically present

- Isolated calibrated Linear SVM candidate and adapter, using the existing TF-IDF pipeline and the
  frozen threshold `0.1456`.
- SMS and email input handling, separate subject/body limits, a normalized combined email limit,
  optional and subject-only email support, and input validation.
- Model score/class/threshold consistency checks; structured response with separate model and
  heuristic evidence; directional supporting/opposing feature terms.
- Configured context and suspicious-phrase indicators, local URL extraction/structural analysis,
  and script/style masking before model and heuristic analysis.
- Explicit candidate loading/inference errors; no fallback to the production model or heuristic
  classification.
- Existing architecture/integration documentation and regression tests.

The source checked is in [the agent](./experimental_integration/message_analysis_agent/agent.py),
[evidence module](./experimental_integration/message_analysis_agent/evidence.py),
[Stage 5 predictor](./experimental_integration/linear_svm_candidate/inference/predictor.py),
[adapter](./experimental_integration/linear_svm_candidate/inference/adapter.py), and
[preprocessor](./experimental_integration/linear_svm_candidate/preprocessing/preprocessor.py).

## Project surfaces reviewed

| Area | Exact project paths |
|---|---|
| Agent and evidence | `experimental_integration/message_analysis_agent/agent.py`; `experimental_integration/message_analysis_agent/evidence.py`; `experimental_integration/message_analysis_agent/README.md`; `experimental_integration/message_analysis_agent/documentation/ARCHITECTURE.md`; `experimental_integration/message_analysis_agent/documentation/INTEGRATION_DOCUMENTATION.md` |
| Stage 5 candidate | `experimental_integration/linear_svm_candidate/inference/predictor.py`; `experimental_integration/linear_svm_candidate/inference/adapter.py`; `experimental_integration/linear_svm_candidate/preprocessing/preprocessor.py`; `experimental_integration/linear_svm_candidate/model/MODEL.md` |
| Candidate artifact and config | `models/experiments/stage4d_20261129/linear_svm.joblib`; `models/phishguard_pipeline.joblib`; `models/thresholds.json`; `config/datasets.json`; `config/settings.json`; `requirements.txt` |
| Preprocessing and heuristics | `src/preprocessing.py`; `src/context_analysis.py`; `src/suspicious_phrases.py`; `src/url_analyzer.py` |
| Existing data and splits | `data/raw/email/Nazario.csv`; `data/raw/email/SpamAssasin.csv`; `data/raw/sms_mendeley/Dataset_5971.csv`; `data/processed/train_set.csv`; `data/processed/validation_set.csv`; `data/processed/test_set.csv` (hash protection only; no record contents used for Stage 10) |
| Tests | `experimental_integration/linear_svm_candidate/tests/test_linear_svm_candidate.py`; `experimental_integration/message_analysis_agent/tests/test_message_analysis_agent.py`; `experimental_integration/message_analysis_agent/tests/test_stage9_regressions.py`; `experimental_integration/message_analysis_agent/tests/test_structured_response.py` |
| API/frontend boundary | `api.py`; `web/src/api.js`; `web/src/App.jsx`; `web/src/components/Composer.jsx`; the experimental agent is not imported or registered there |
| Evaluation and stage evidence | `reports/model_experiment_summary.md`; `reports/stage4e_20261129/final_test_summary.md`; `STAGE7_VALIDATION_REPORT.md`; `STAGE7_FALSE_POSITIVE_INVESTIGATION.md`; `STAGE7_6_EMAIL_EVALUATION_AND_WARNING_REVIEW.md`; `STAGE8A_IMPLEMENTATION_REPORT.md`; `STAGE8A_TEST_RESULTS.md`; `STAGE8B_DATA_PROVENANCE.md`; `STAGE8B_DATA_QUALITY_REPORT.md`; Stage 8B.1–8B.4 source, permission, contact and completion reports; the four Stage 9 final reports |

## Open findings

1. **Artifact/runtime warning:** the actual candidate pickle was serialized with scikit-learn
   1.9.0, not the declared 1.9.1. Loading and a smoke inference work in 1.9.1, but warning-free
   compatibility and reproducibility have not been established.
2. **Selection rationale unresolved:** Stage 4D validation ranks Multinomial Naive Bayes above
   Linear SVM on F2. Stage 5 calls Linear SVM selected but the available contemporaneous records do
   not explain the choice. Stage 4E says its held-out test was not used for selection; that statement
   is recorded, but the decision process cannot be independently reconstructed from available
   evidence.
3. **No independent real-world email evaluation:** Stage 4E uses source-confounded data and Stage 7
   uses only 40 synthetic examples. Avocado remains **NOT APPROVED FOR COLLECTION**; no Stage 8B
   source passed the permission gate.
4. **Test scope:** 66 existing Stage 5/6 tests passed under Python 3.11.5. Stage 9's combined
   project run recorded 233 passed and 20 production-model version warnings. A full Stage 5/6 run
   under the pinned Python 3.12 environment was not performed because pytest was not installed there
   and approval covered only the isolated ML dependencies.
5. **Integration not tested:** the agent is not connected to the production API or frontend.
   Existing API consumers use a different contract; future integration needs an explicit adapter,
   error mapping, schema compatibility tests, privacy review, and release approval.
6. **Security/privacy boundaries:** the agent contains no observed external transmission, URL
   fetching/resolution, attachment execution, or message logging. Responses can contain matched
   message excerpts and complete URLs. `joblib.load` must only load a trusted, integrity-checked
   artifact.

## Readiness conclusions

| Area | Status | Basis |
|---|---|---|
| Model implementation | **PARTIALLY COMPLETE** | Artifact loads and predicts; version warning and unresolved selection provenance remain. |
| Agent functionality | **PARTIALLY COMPLETE** | Core input/evidence/output path is implemented; complete release qualification is not established. |
| Testing | **PARTIALLY COMPLETE** | 66 isolated tests pass in Python 3.11; no full pinned-runtime run or independent benchmark. |
| Research validation | **INCOMPLETE** | No independent real-world evaluation; synthetic diagnostic only. |
| Security/privacy | **PARTIALLY COMPLETE** | Local-only analysis observed; artifact trust and caller-side response/data handling need controls. |
| Production integration | **BLOCKED** | Not integrated; rights, runtime, interface and operational approval remain open. |
| Overall technical completion | **INCOMPLETE** | The preceding unresolved items preclude a complete/readiness claim. |

See the linked [Stage 10 final status](./STAGE10_FINAL_STATUS.md) and topic reports for the
selection, data/permission, test, security, release, and protection evidence. No next stage is
authorized by completion of this audit.
