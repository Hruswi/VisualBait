# Stage 4D: Training and Validation Experiment

Generated: 2026-11-29T16:12:07+00:00

## Scope
- Training file: `train_set.csv`
- Selection file: `validation_set.csv`
- Test file: **not read or evaluated**
- Existing production pipeline and thresholds: **not modified**

## Ranking
1. `multinomial_naive_bayes`: F2=0.9836, recall=0.9897, false negatives=3, precision=0.9599
2. `linear_svm`: F2=0.9809, recall=0.9897, false negatives=3, precision=0.9472
3. `logistic_regression_baseline`: F2=0.9733, recall=0.9793, false negatives=6, precision=0.9498
4. `random_forest`: F2=0.9689, recall=0.9897, false negatives=3, precision=0.8941

## Validation Metrics

| Model | Threshold type | Threshold | Accuracy | Precision | Recall | F1 | F2 | FP | FN | ROC-AUC | PR-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `logistic_regression_baseline` | default | 0.5000 | 0.9865 | 0.9589 | 0.9655 | 0.9622 | 0.9642 | 12 | 10 | 0.9972821598182944 | 0.991746853282144 |
| `logistic_regression_baseline` | validation F2 | 0.4348 | 0.9871 | 0.9498 | 0.9793 | 0.9643 | 0.9733 | 15 | 6 | 0.9972821598182944 | 0.991746853282144 |
| `multinomial_naive_bayes` | default | 0.5000 | 0.9883 | 0.9593 | 0.9759 | 0.9675 | 0.9725 | 12 | 7 | 0.9967995044393971 | 0.9929752039993183 |
| `multinomial_naive_bayes` | validation F2 | 0.2371 | 0.9908 | 0.9599 | 0.9897 | 0.9745 | 0.9836 | 12 | 3 | 0.9967995044393971 | 0.9929752039993183 |
| `linear_svm` | default | 0.5000 | 0.9938 | 0.9861 | 0.9793 | 0.9827 | 0.9807 | 4 | 6 | 0.999045013421433 | 0.9966121258903072 |
| `linear_svm` | validation F2 | 0.1456 | 0.9883 | 0.9472 | 0.9897 | 0.9680 | 0.9809 | 16 | 3 | 0.999045013421433 | 0.9966121258903072 |
| `random_forest` | default | 0.5000 | 0.9754 | 0.9883 | 0.8724 | 0.9267 | 0.8934 | 3 | 37 | 0.9971453644435267 | 0.9913366685480294 |
| `random_forest` | validation F2 | 0.3084 | 0.9772 | 0.8941 | 0.9897 | 0.9394 | 0.9689 | 34 | 3 | 0.9971453644435267 | 0.9913366685480294 |

## Channel and Source Results

### `logistic_regression_baseline`

| Threshold | Group | Messages | Accuracy | Precision | Recall | F1 | F2 | FP | FN |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| default threshold | overall | 1626 | 0.9865 | 0.9589 | 0.9655 | 0.9622 | 0.9642 | 12 | 10 |
| default threshold | email | 840 | 0.9833 | 0.9736 | 0.9651 | 0.9693 | 0.9668 | 6 | 8 |
| default threshold | sms | 786 | 0.9898 | 0.9077 | 0.9672 | 0.9365 | 0.9547 | 6 | 2 |
| default threshold | nazario_phishing_email | 229 | 0.9651 | 1.0000 | 0.9651 | 0.9822 | 0.9719 | 0 | 8 |
| default threshold | spamassassin_email | 611 | 0.9902 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 6 | 0 |
| default threshold | mendeley_sms_phishing | 786 | 0.9898 | 0.9077 | 0.9672 | 0.9365 | 0.9547 | 6 | 2 |
| validation optimized threshold | overall | 1626 | 0.9871 | 0.9498 | 0.9793 | 0.9643 | 0.9733 | 15 | 6 |
| validation optimized threshold | email | 840 | 0.9857 | 0.9697 | 0.9782 | 0.9739 | 0.9765 | 7 | 5 |
| validation optimized threshold | sms | 786 | 0.9885 | 0.8824 | 0.9836 | 0.9302 | 0.9615 | 8 | 1 |
| validation optimized threshold | nazario_phishing_email | 229 | 0.9782 | 1.0000 | 0.9782 | 0.9890 | 0.9825 | 0 | 5 |
| validation optimized threshold | spamassassin_email | 611 | 0.9885 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 7 | 0 |
| validation optimized threshold | mendeley_sms_phishing | 786 | 0.9885 | 0.8824 | 0.9836 | 0.9302 | 0.9615 | 8 | 1 |

### `multinomial_naive_bayes`

| Threshold | Group | Messages | Accuracy | Precision | Recall | F1 | F2 | FP | FN |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| default threshold | overall | 1626 | 0.9883 | 0.9593 | 0.9759 | 0.9675 | 0.9725 | 12 | 7 |
| default threshold | email | 840 | 0.9905 | 0.9868 | 0.9782 | 0.9825 | 0.9799 | 3 | 5 |
| default threshold | sms | 786 | 0.9860 | 0.8676 | 0.9672 | 0.9147 | 0.9455 | 9 | 2 |
| default threshold | nazario_phishing_email | 229 | 0.9782 | 1.0000 | 0.9782 | 0.9890 | 0.9825 | 0 | 5 |
| default threshold | spamassassin_email | 611 | 0.9951 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 3 | 0 |
| default threshold | mendeley_sms_phishing | 786 | 0.9860 | 0.8676 | 0.9672 | 0.9147 | 0.9455 | 9 | 2 |
| validation optimized threshold | overall | 1626 | 0.9908 | 0.9599 | 0.9897 | 0.9745 | 0.9836 | 12 | 3 |
| validation optimized threshold | email | 840 | 0.9952 | 0.9870 | 0.9956 | 0.9913 | 0.9939 | 3 | 1 |
| validation optimized threshold | sms | 786 | 0.9860 | 0.8676 | 0.9672 | 0.9147 | 0.9455 | 9 | 2 |
| validation optimized threshold | nazario_phishing_email | 229 | 0.9956 | 1.0000 | 0.9956 | 0.9978 | 0.9965 | 0 | 1 |
| validation optimized threshold | spamassassin_email | 611 | 0.9951 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 3 | 0 |
| validation optimized threshold | mendeley_sms_phishing | 786 | 0.9860 | 0.8676 | 0.9672 | 0.9147 | 0.9455 | 9 | 2 |

### `linear_svm`

| Threshold | Group | Messages | Accuracy | Precision | Recall | F1 | F2 | FP | FN |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| default threshold | overall | 1626 | 0.9938 | 0.9861 | 0.9793 | 0.9827 | 0.9807 | 4 | 6 |
| default threshold | email | 840 | 0.9929 | 0.9956 | 0.9782 | 0.9868 | 0.9816 | 1 | 5 |
| default threshold | sms | 786 | 0.9949 | 0.9524 | 0.9836 | 0.9677 | 0.9772 | 3 | 1 |
| default threshold | nazario_phishing_email | 229 | 0.9782 | 1.0000 | 0.9782 | 0.9890 | 0.9825 | 0 | 5 |
| default threshold | spamassassin_email | 611 | 0.9984 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1 | 0 |
| default threshold | mendeley_sms_phishing | 786 | 0.9949 | 0.9524 | 0.9836 | 0.9677 | 0.9772 | 3 | 1 |
| validation optimized threshold | overall | 1626 | 0.9883 | 0.9472 | 0.9897 | 0.9680 | 0.9809 | 16 | 3 |
| validation optimized threshold | email | 840 | 0.9905 | 0.9742 | 0.9913 | 0.9827 | 0.9878 | 6 | 2 |
| validation optimized threshold | sms | 786 | 0.9860 | 0.8571 | 0.9836 | 0.9160 | 0.9554 | 10 | 1 |
| validation optimized threshold | nazario_phishing_email | 229 | 0.9913 | 1.0000 | 0.9913 | 0.9956 | 0.9930 | 0 | 2 |
| validation optimized threshold | spamassassin_email | 611 | 0.9902 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 6 | 0 |
| validation optimized threshold | mendeley_sms_phishing | 786 | 0.9860 | 0.8571 | 0.9836 | 0.9160 | 0.9554 | 10 | 1 |

### `random_forest`

| Threshold | Group | Messages | Accuracy | Precision | Recall | F1 | F2 | FP | FN |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| default threshold | overall | 1626 | 0.9754 | 0.9883 | 0.8724 | 0.9267 | 0.8934 | 3 | 37 |
| default threshold | email | 840 | 0.9762 | 0.9906 | 0.9214 | 0.9548 | 0.9345 | 2 | 18 |
| default threshold | sms | 786 | 0.9746 | 0.9767 | 0.6885 | 0.8077 | 0.7317 | 1 | 19 |
| default threshold | nazario_phishing_email | 229 | 0.9214 | 1.0000 | 0.9214 | 0.9591 | 0.9361 | 0 | 18 |
| default threshold | spamassassin_email | 611 | 0.9967 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 2 | 0 |
| default threshold | mendeley_sms_phishing | 786 | 0.9746 | 0.9767 | 0.6885 | 0.8077 | 0.7317 | 1 | 19 |
| validation optimized threshold | overall | 1626 | 0.9772 | 0.8941 | 0.9897 | 0.9394 | 0.9689 | 34 | 3 |
| validation optimized threshold | email | 840 | 0.9845 | 0.9538 | 0.9913 | 0.9722 | 0.9835 | 11 | 2 |
| validation optimized threshold | sms | 786 | 0.9695 | 0.7229 | 0.9836 | 0.8333 | 0.9174 | 23 | 1 |
| validation optimized threshold | nazario_phishing_email | 229 | 0.9913 | 1.0000 | 0.9913 | 0.9956 | 0.9930 | 0 | 2 |
| validation optimized threshold | spamassassin_email | 611 | 0.9820 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 11 | 0 |
| validation optimized threshold | mendeley_sms_phishing | 786 | 0.9695 | 0.7229 | 0.9836 | 0.8333 | 0.9174 | 23 | 1 |
