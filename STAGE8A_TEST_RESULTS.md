# Stage 8A Test Results

## Final run

Command:

```text
python -m pytest -q experimental_integration\linear_svm_candidate\tests experimental_integration\message_analysis_agent\tests
```

Result: **50 passed in 4.98 seconds**.

| Suite | Tests | Result |
|---|---:|---|
| Stage 5 Linear SVM candidate | 18 | Passed |
| Stage 6 agent suite, including Stage 8A additions | 32 | Passed |
| Combined | 50 | Passed |

## Stage 8A scenarios covered

- A model-legitimate result with `payment_pressure` evidence stays legitimate and explicitly warns of the separate heuristic finding.
- A model-phishing result with no context, phrase, or structural URL indicators explicitly says no indicators were found without implying safety.
- A configured suspicious phrase such as “Click here” is distinguished from an extracted URL.
- Actual HTTP and HTTPS URLs are exposed in `evidence.extracted_urls` and receive scheme-specific, non-conclusive security notes.
- A message with no URL receives no URL-specific HTTP/HTTPS security note and explicitly reports that no actual URL was detected.
- Scores below, exactly at, and above the frozen threshold exercise classification and near-threshold warning behavior.
- Existing top-level response and evidence fields remain present; additions are backward-compatible at the data-shape level.
- The real candidate's output label, score, and threshold match the agent output; the threshold remains `0.1456`.
- Missing-model tests continue to require explicit `FileNotFoundError`; injected inference failure propagates and does not fall back.
- Existing Stage 5 and Stage 6 regression tests remain passing.

## Test development note

Before implementing the Stage 8A behavior, the new focused assertions failed against the old response behavior, as expected. After the implementation and test refinement, the final combined suite passed. No test result required model or threshold changes.

## Static validation

Pylance diagnostics returned no items for `agent.py`, `evidence.py`, and `test_message_analysis_agent.py`.

## Scope limitation

The production API/frontend and full project suite were not run because this stage is limited to the isolated agent. No dataset evaluation or model performance claim was added.
