# Automated Test Results

Command:

`python -m pytest -q experimental_integration\linear_svm_candidate\tests\test_linear_svm_candidate.py`

Result: **18 passed in 5.76 seconds**

Covered cases:

- Selected model loads and exposes classes `[0, 1]`
- Frozen threshold is `0.1456`
- Legitimate-style unseen messages
- Phishing-style unseen messages
- Empty and whitespace-only messages
- Non-string input
- HTML and unseen text formats
- Threshold values below, exactly at, and above `0.1456`
- Pipeline preprocessing consistency
- Independent future adapter behavior
- Unknown-channel rejection

The held-out `test_set.csv` was not read by these tests.
