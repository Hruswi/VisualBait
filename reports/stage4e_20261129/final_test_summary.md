# Stage 4E: Final Independent Test Evaluation

Generated: 2026-11-29T16:29:37+00:00

## Scope
- Test set only
- Test rows: 1,626
- Legitimate: 1,336
- Phishing: 290
- Test SHA-256: `0ACD30CB6B86728E3B1F29FCAEA73BD131DCF7CCD1C72C8BC8216E097A4D4564`
- No retraining or threshold tuning
- No model selection based on test results

## Dependency Compatibility
- Runtime scikit-learn: `1.9.0`
- Project requirement: `scikit-learn==1.9.1`
- 1.9.1 compatibility could not be established directly because the experiment runtime uses 1.9.0.
- Loading and execution succeeded under 1.9.0 for all loaded experimental models.

## Overall Comparison

| Model | Threshold type | Threshold | Accuracy | Precision | Recall | F1 | F2 | FP | FN | ROC-AUC | PR-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `logistic_regression_baseline` | default | 0.5000 | 0.9877 | 0.9655 | 0.9655 | 0.9655 | 0.9655 | 10 | 10 | 0.9989520958083832 | 0.9953187496160887 |
| `logistic_regression_baseline` | frozen validation | 0.4348 | 0.9846 | 0.9431 | 0.9724 | 0.9576 | 0.9664 | 17 | 8 | 0.9989520958083832 | 0.9953187496160887 |
| `multinomial_naive_bayes` | default | 0.5000 | 0.9914 | 0.9792 | 0.9724 | 0.9758 | 0.9738 | 6 | 8 | 0.9991611604377452 | 0.9966230171034932 |
| `multinomial_naive_bayes` | frozen validation | 0.2371 | 0.9902 | 0.9628 | 0.9828 | 0.9727 | 0.9787 | 11 | 5 | 0.9991611604377452 | 0.9966230171034932 |
| `linear_svm` | default | 0.5000 | 0.9908 | 0.9791 | 0.9690 | 0.9740 | 0.9710 | 6 | 9 | 0.9996541399958703 | 0.9984387707813243 |
| `linear_svm` | frozen validation | 0.1456 | 0.9883 | 0.9414 | 0.9966 | 0.9682 | 0.9850 | 18 | 1 | 0.9996541399958703 | 0.9984387707813243 |
| `random_forest` | default | 0.5000 | 0.9797 | 0.9923 | 0.8931 | 0.9401 | 0.9113 | 2 | 31 | 0.9986397893867437 | 0.9941940632475498 |
| `random_forest` | frozen validation | 0.3084 | 0.9711 | 0.8671 | 0.9897 | 0.9243 | 0.9624 | 44 | 3 | 0.9986397893867437 | 0.9941940632475498 |

## Frozen-Threshold Test Ranking

1. `linear_svm`: F2=0.9850, recall=0.9966, false negatives=1, precision=0.9414
2. `multinomial_naive_bayes`: F2=0.9787, recall=0.9828, false negatives=5, precision=0.9628
3. `logistic_regression_baseline`: F2=0.9664, recall=0.9724, false negatives=8, precision=0.9431
4. `random_forest`: F2=0.9624, recall=0.9897, false negatives=3, precision=0.8671

## Channel and Source Results

### `logistic_regression_baseline`

| Threshold | Group | Messages | Accuracy | Precision | Recall | F1 | F2 | FP | FN | ROC-AUC | PR-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | overall | 1626 | 0.9877 | 0.9655 | 0.9655 | 0.9655 | 0.9655 | 10 | 10 | 0.9989520958083832 | 0.9953187496160887 |
| default | email | 841 | 0.9929 | 0.9912 | 0.9825 | 0.9868 | 0.9843 | 2 | 4 | 0.9996575049233667 | 0.9991194955822895 |
| default | sms | 785 | 0.9822 | 0.8730 | 0.9016 | 0.8871 | 0.8958 | 8 | 6 | 0.9963771397518341 | 0.9574680572913008 |
| default | nazario_phishing_email | 229 | 0.9825 | 1.0000 | 0.9825 | 0.9912 | 0.9860 | 0 | 4 | n/a | 1.0 |
| default | spamassassin_email | 612 | 0.9967 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 2 | 0 | n/a | n/a |
| default | mendeley_sms_phishing | 785 | 0.9822 | 0.8730 | 0.9016 | 0.8871 | 0.8958 | 8 | 6 | 0.9963771397518341 | 0.9574680572913008 |
| frozen validation | overall | 1626 | 0.9846 | 0.9431 | 0.9724 | 0.9576 | 0.9664 | 17 | 8 | 0.9989520958083832 | 0.9953187496160887 |
| frozen validation | email | 841 | 0.9881 | 0.9740 | 0.9825 | 0.9783 | 0.9808 | 6 | 4 | 0.9996575049233667 | 0.9991194955822895 |
| frozen validation | sms | 785 | 0.9809 | 0.8382 | 0.9344 | 0.8837 | 0.9135 | 11 | 4 | 0.9963771397518341 | 0.9574680572913008 |
| frozen validation | nazario_phishing_email | 229 | 0.9825 | 1.0000 | 0.9825 | 0.9912 | 0.9860 | 0 | 4 | n/a | 1.0 |
| frozen validation | spamassassin_email | 612 | 0.9902 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 6 | 0 | n/a | n/a |
| frozen validation | mendeley_sms_phishing | 785 | 0.9809 | 0.8382 | 0.9344 | 0.8837 | 0.9135 | 11 | 4 | 0.9963771397518341 | 0.9574680572913008 |

### `multinomial_naive_bayes`

| Threshold | Group | Messages | Accuracy | Precision | Recall | F1 | F2 | FP | FN | ROC-AUC | PR-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | overall | 1626 | 0.9914 | 0.9792 | 0.9724 | 0.9758 | 0.9738 | 6 | 8 | 0.9991611604377452 | 0.9966230171034932 |
| default | email | 841 | 0.9976 | 0.9956 | 0.9956 | 0.9956 | 0.9956 | 1 | 1 | 0.9999500528013243 | 0.999867574473986 |
| default | sms | 785 | 0.9847 | 0.9153 | 0.8852 | 0.9000 | 0.8911 | 5 | 7 | 0.9944072094918939 | 0.9569037489986094 |
| default | nazario_phishing_email | 229 | 0.9956 | 1.0000 | 0.9956 | 0.9978 | 0.9965 | 0 | 1 | n/a | 1.0 |
| default | spamassassin_email | 612 | 0.9984 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1 | 0 | n/a | n/a |
| default | mendeley_sms_phishing | 785 | 0.9847 | 0.9153 | 0.8852 | 0.9000 | 0.8911 | 5 | 7 | 0.9944072094918939 | 0.9569037489986094 |
| frozen validation | overall | 1626 | 0.9902 | 0.9628 | 0.9828 | 0.9727 | 0.9787 | 11 | 5 | 0.9991611604377452 | 0.9966230171034932 |
| frozen validation | email | 841 | 0.9952 | 0.9870 | 0.9956 | 0.9913 | 0.9939 | 3 | 1 | 0.9999500528013243 | 0.999867574473986 |
| frozen validation | sms | 785 | 0.9847 | 0.8769 | 0.9344 | 0.9048 | 0.9223 | 8 | 4 | 0.9944072094918939 | 0.9569037489986094 |
| frozen validation | nazario_phishing_email | 229 | 0.9956 | 1.0000 | 0.9956 | 0.9978 | 0.9965 | 0 | 1 | n/a | 1.0 |
| frozen validation | spamassassin_email | 612 | 0.9951 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 3 | 0 | n/a | n/a |
| frozen validation | mendeley_sms_phishing | 785 | 0.9847 | 0.8769 | 0.9344 | 0.9048 | 0.9223 | 8 | 4 | 0.9944072094918939 | 0.9569037489986094 |

### `linear_svm`

| Threshold | Group | Messages | Accuracy | Precision | Recall | F1 | F2 | FP | FN | ROC-AUC | PR-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | overall | 1626 | 0.9908 | 0.9791 | 0.9690 | 0.9740 | 0.9710 | 6 | 9 | 0.9996541399958703 | 0.9984387707813243 |
| default | email | 841 | 0.9941 | 0.9956 | 0.9825 | 0.9890 | 0.9851 | 1 | 4 | 0.9999072409167452 | 0.9997555995961349 |
| default | sms | 785 | 0.9873 | 0.9180 | 0.9180 | 0.9180 | 0.9180 | 5 | 5 | 0.9985961416538357 | 0.9838506718590267 |
| default | nazario_phishing_email | 229 | 0.9825 | 1.0000 | 0.9825 | 0.9912 | 0.9860 | 0 | 4 | n/a | 1.0 |
| default | spamassassin_email | 612 | 0.9984 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1 | 0 | n/a | n/a |
| default | mendeley_sms_phishing | 785 | 0.9873 | 0.9180 | 0.9180 | 0.9180 | 0.9180 | 5 | 5 | 0.9985961416538357 | 0.9838506718590267 |
| frozen validation | overall | 1626 | 0.9883 | 0.9414 | 0.9966 | 0.9682 | 0.9850 | 18 | 1 | 0.9996541399958703 | 0.9984387707813243 |
| frozen validation | email | 841 | 0.9929 | 0.9745 | 1.0000 | 0.9871 | 0.9948 | 6 | 0 | 0.9999072409167452 | 0.9997555995961349 |
| frozen validation | sms | 785 | 0.9834 | 0.8333 | 0.9836 | 0.9023 | 0.9494 | 12 | 1 | 0.9985961416538357 | 0.9838506718590267 |
| frozen validation | nazario_phishing_email | 229 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0 | 0 | n/a | 1.0 |
| frozen validation | spamassassin_email | 612 | 0.9902 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 6 | 0 | n/a | n/a |
| frozen validation | mendeley_sms_phishing | 785 | 0.9834 | 0.8333 | 0.9836 | 0.9023 | 0.9494 | 12 | 1 | 0.9985961416538357 | 0.9838506718590267 |

### `random_forest`

| Threshold | Group | Messages | Accuracy | Precision | Recall | F1 | F2 | FP | FN | ROC-AUC | PR-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | overall | 1626 | 0.9797 | 0.9923 | 0.8931 | 0.9401 | 0.9113 | 2 | 31 | 0.9986397893867437 | 0.9941940632475498 |
| default | email | 841 | 0.9881 | 0.9955 | 0.9607 | 0.9778 | 0.9675 | 1 | 9 | 0.9995219339555327 | 0.9987491039525076 |
| default | sms | 785 | 0.9707 | 0.9750 | 0.6393 | 0.7723 | 0.6866 | 1 | 22 | 0.9956299248256499 | 0.9575306341367562 |
| default | nazario_phishing_email | 229 | 0.9607 | 1.0000 | 0.9607 | 0.9800 | 0.9683 | 0 | 9 | n/a | 1.0 |
| default | spamassassin_email | 612 | 0.9984 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1 | 0 | n/a | n/a |
| default | mendeley_sms_phishing | 785 | 0.9707 | 0.9750 | 0.6393 | 0.7723 | 0.6866 | 1 | 22 | 0.9956299248256499 | 0.9575306341367562 |
| frozen validation | overall | 1626 | 0.9711 | 0.8671 | 0.9897 | 0.9243 | 0.9624 | 44 | 3 | 0.9986397893867437 | 0.9941940632475498 |
| frozen validation | email | 841 | 0.9857 | 0.9578 | 0.9913 | 0.9742 | 0.9844 | 10 | 2 | 0.9995219339555327 | 0.9987491039525076 |
| frozen validation | sms | 785 | 0.9554 | 0.6383 | 0.9836 | 0.7742 | 0.8876 | 34 | 1 | 0.9956299248256499 | 0.9575306341367562 |
| frozen validation | nazario_phishing_email | 229 | 0.9913 | 1.0000 | 0.9913 | 0.9956 | 0.9930 | 0 | 2 | n/a | 1.0 |
| frozen validation | spamassassin_email | 612 | 0.9837 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 10 | 0 | n/a | n/a |
| frozen validation | mendeley_sms_phishing | 785 | 0.9554 | 0.6383 | 0.9836 | 0.7742 | 0.8876 | 34 | 1 | 0.9956299248256499 | 0.9575306341367562 |

## Source-Specific Limitations

- Nazario contains 229 phishing-only test records; recall is meaningful, but ROC-AUC is undefined.
- SpamAssassin contains 611 legitimate-only test records; ROC-AUC and phishing precision/recall are undefined or degenerate.
- Mendeley contains both classes and therefore provides meaningful phishing and legitimate metrics.

## Protected-File Verification

- Protected artifacts unchanged: `True`
- The production pipeline and thresholds were not modified.
- No prepared dataset or split file was modified.
- No experimental model was rewritten.

No production replacement occurred.