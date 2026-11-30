# Independent Synthetic Metrics Report

## Dataset statement

The independent Stage 7 set contains 40 manually prepared labeled examples:

- SMS: 20 messages, 10 legitimate and 10 phishing.
- Email: 20 messages, 10 legitimate and 10 phishing.

These examples are synthetic and small. They are not a real-world validation dataset and must not be presented as real-world accuracy.

The existing held-out test split was not used for additional tuning or as independent evidence.

## SMS

Confusion matrix:

|  | Predicted legitimate | Predicted phishing |
|---|---:|---:|
| Actual legitimate | 8 | 2 |
| Actual phishing | 0 | 10 |

- Accuracy: 0.9000
- Precision: 0.8333
- Recall: 1.0000
- F1: 0.9091
- F2: 0.9615
- False positives: 2
- False negatives: 0

## Email

Confusion matrix:

|  | Predicted legitimate | Predicted phishing |
|---|---:|---:|
| Actual legitimate | 4 | 6 |
| Actual phishing | 1 | 9 |

- Accuracy: 0.6500
- Precision: 0.6000
- Recall: 0.9000
- F1: 0.7200
- F2: 0.8182
- False positives: 6
- False negatives: 1

## Interpretive caution

The email result is weak and demonstrates likely channel and vocabulary sensitivity. It may be influenced by the manually selected examples and small sample size. No threshold was changed. These metrics do not compare against or replace the original held-out test evaluation.
