# VisualBait Stage 10 — Model Selection Reconciliation

## Decision

**Selection rationale: NOT VERIFIED. Do not reconstruct or revise the selection from held-out
results.** The available record supports that the Stage 5 Linear SVM candidate and its threshold
`0.1456` were carried forward. It does not explain why Linear SVM was chosen over the Stage 4D
validation F2 leader. Stage 4E explicitly says no model selection was based on test results; the
available documents do not independently establish the full decision process.

## Evidence from the record

| Stage | Documented result | What it establishes | What it does not establish |
|---|---|---|---|
| 4D training/validation | The test set was not read. Validation F2: Multinomial Naive Bayes `0.9836`; Linear SVM `0.9809`; Logistic Regression `0.9733`; Random Forest `0.9689`. The SVM validation-selected threshold was `0.1456`. | Validation ranking and threshold recorded in `reports/model_experiment_summary.md`. | No documented selection rule or decision explaining why SVM, rather than the F2 leader, was advanced. |
| Stage 5 candidate | Names Linear SVM as the isolated candidate selected during Stage 4D and uses its frozen pipeline/threshold. | Candidate identity, artifact path, adapter and threshold. | Does not provide a contemporaneous comparison rationale sufficient to reconcile the ranking difference. |
| Stage 4E test | 1,626 records: 1,336 legitimate, 290 phishing. At frozen validation threshold, SVM F2 `0.9850`, recall `0.9966`, precision `0.9414`, FP 18, FN 1. Report states “No model selection based on test results.” | The report's declared test protocol and observed benchmark metrics. | Does not retroactively document the Stage 4D/5 selection rationale. The test results must not be used to justify a new choice. |
| Stage 9/10 | Stage 9 metadata now says the selection rationale is unresolved. Stage 10 confirmed actual candidate inference but saw a scikit-learn artifact version warning. | Current code/documentation preserve the uncertainty and the threshold. | Runtime success cannot establish model-selection independence. |

## Benchmark source limitations

The test set contains an email subset with 229 Nazario phishing-only records and 612 SpamAssassin
ham-only records (the report's remaining records are SMS). The email classes therefore come from
different sources and do not form a source-balanced, independent real-world email sample. The SMS
subset is associated with the Mendeley source. Reported overall metrics are benchmark results for
this composition, not general email accuracy or an independently sampled real-world performance
claim.

Stage 7 separately evaluated 40 manually prepared synthetic examples: 20 SMS and 20 email, each
balanced 10/10 by label. The synthetic email result was accuracy 0.65, precision 0.60, recall 0.90,
F1 0.72, F2 0.8182, FP 6 and FN 1. These are diagnostic results only, not a population estimate.

## Required handling

- Keep the candidate and frozen threshold unchanged pending explicit approval.
- Preserve the Stage 4E statement that test results were not used for model selection, while
  distinguishing it from independently verified process evidence.
- Do not cite Stage 4E's favorable SVM ranking as selection justification.
- Do not compare the existing held-out test set to a later evaluation as if it were a new
  independent dataset.
- If contemporaneous decision records exist, review them before making a selection claim. If they
  do not, document the rationale as unresolved; any new model-selection exercise requires an
  approved, clean protocol and must not reuse the held-out set.

## Source documents

- `reports/model_experiment_summary.md`
- `reports/stage4e_20261129/final_test_summary.md`
- `experimental_integration/linear_svm_candidate/documentation/STAGE5_COMPLETION.md`
- `experimental_integration/linear_svm_candidate/documentation/INTEGRATION.md`
- `experimental_integration/message_analysis_agent/agent.py`
- `STAGE9_FINAL_IMPLEMENTATION_REPORT.md`

No model, dataset, threshold, or selection decision was changed in Stage 10.
