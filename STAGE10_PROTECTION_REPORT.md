# VisualBait Stage 10 — Protection and Change Report

## Change inventory

Created the nine Stage 10 reports listed below. Updated only two pre-existing documentation files:

- `README.md` — adds a Stage 10 compatibility caveat and report links.
- `experimental_integration/message_analysis_agent/README.md` — records the narrow Python 3.12
  smoke test and candidate artifact version warning, and links to Stage 10 reports.

Created reports:

1. `STAGE10_TECHNICAL_COMPLETION_REPORT.md`
2. `STAGE10_MODEL_COMPATIBILITY_REPORT.md`
3. `STAGE10_MODEL_SELECTION_RECONCILIATION.md`
4. `STAGE10_INDEPENDENT_DATASET_AND_PERMISSION_REPORT.md`
5. `STAGE10_FUNCTIONAL_TEST_REPORT.md`
6. `STAGE10_SECURITY_AND_PRIVACY_REPORT.md`
7. `STAGE10_GITHUB_RELEASE_CHECKLIST.md`
8. `STAGE10_PROTECTION_REPORT.md`
9. `STAGE10_FINAL_STATUS.md`

The nine new reports were created after the pre-documentation snapshot and are therefore expected
new project files. All 184 files present in the full pre-documentation inventory were hashed before
the documentation edits; the external inventory is not part of the project.

Final comparison against that 184-file inventory found exactly the two intended documentation
modifications listed above, no missing pre-existing files, and exactly the nine Stage 10 reports as
new project files. The 134-path Stage 10 protection baseline was also checked after runtime
verification and before documentation edits; all 134 hashes matched. No implementation, model,
threshold, dataset, API, frontend, or pre-existing report changed.

## Protected-file verification

The Stage 10 pre-change SHA-256 baseline contains 134 selected project paths. After runtime smoke
checks and before documentation edits, all 134 matched the baseline. A separate direct pre-change
hash check also recorded the following protected hashes, consistent with the Stage 9 protection
record:

| Protected item | SHA-256 |
|---|---|
| Candidate Linear SVM artifact | `9b1c27a67f834e611cee06156dfd2b5f0cab5d81517c2d505444d4ac7cd55e50` |
| Production pipeline | `3089a61bf262354874b277ac607ec08f82fe46f622d47f46b8ca7ae2299abb5e` |
| Production thresholds | `395d5aa3eb1b418c5f51ff9bf0ebe3badffb97209cf0b62f09981e121ab3816f` |
| Stage 4D Logistic Regression artifact | `3a60feeb2bf61283aae366e5d180388c9f75f2e7efcad4b1c20a8f0f997003f2` |
| Stage 4D Multinomial Naive Bayes artifact | `f61b2a0fbb31053846993e293bb0f644de00075cfcf72217908a6b2c198105e4` |
| Stage 4D Random Forest artifact | `227a05afe81e31581ad058c088ed98418601d2c8e1646053517cc67bb7ff0ee4` |

The following were also included in the before/after protected checks: candidate and production
models, threshold files, raw and processed datasets and splits, Stage 5/6 implementation and tests,
production API/source files, and frontend files. The final baseline comparison found no changes to
these protected paths. The threshold constant remains exactly `0.1456`.

## Environment and test side effects

Python 3.12.10 and the isolated compatibility environment were installed/created outside the
project after user approval. ML dependencies were installed only in that external environment.
The existing project `requirements.txt`, project virtual environment, source, model and data were
not changed. Existing Stage 5/6 tests passed; the full run did not change any of the 134 selected
baseline paths before documentation work. The repository already contained `.pytest_cache` and
Python bytecode caches before the test run; pytest may refresh or add ignored cache/bytecode files.
Those transient paths are not in the 134-path baseline, and their exact pre-test hashes were not
captured, so cache-only pre/post equality is **NOT VERIFIED**. They were not cleaned up. Git metadata
is absent, so Git status, remotes, and effective ignore behavior cannot be verified.

No records were downloaded, copied, or used for new evaluation; no email/contact was sent; no model
was trained/retrained/tuned; no threshold changed; no production integration or GitHub push occurred.
