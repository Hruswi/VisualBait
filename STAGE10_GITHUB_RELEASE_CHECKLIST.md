# VisualBait Stage 10 — GitHub Release Checklist

## Decision

**Not ready for public release or push.** The project folder has no `.git` metadata, so repository
history, configured remotes, staged files, and effective ignore behavior cannot be checked.
Separately, rights to redistribute the experimental model and underlying data remain unresolved.
No Git repository was initialized and no remote or push was created.

## Blocking items

- [ ] Resolve the model artifact's scikit-learn serialization mismatch. The current candidate
  artifact emits `InconsistentVersionWarning` in the declared 1.9.1 environment because it records
  1.9.0.
- [ ] Establish and document model-selection rationale from contemporaneous evidence, or continue
  to state it is unresolved. Do not use Stage 4E test ranking to backfill the rationale.
- [ ] Obtain rights/legal/privacy review covering model artifact distribution and any underlying
  dataset obligations. Public availability or an uploader-selected license alone is insufficient.
- [ ] Keep all data-source candidates blocked until the Stage 8B go/no-go gate passes. In particular,
  Avocado remains **NOT APPROVED FOR COLLECTION**; no inquiry was sent.
- [ ] Avoid research-performance claims based on the source-confounded Stage 4E benchmark or small
  synthetic Stage 7 set as if they were independent real-world email accuracy.
- [ ] Re-read public-bound documentation for personal paths, secrets, email excerpts and data
  records immediately before any proposed release.
- [ ] Only after explicit user approval, initialize/use a repository and inspect its exact staged
  paths; test ignore behavior with Git tooling and confirm no protected artifact/data is staged.

## Size and artifact controls

The experimental Linear SVM artifact is approximately 3.15 MB, below GitHub's 100 MB per-file
limit; size alone does not require Git LFS. Direct Git storage, Git LFS, or another hosting service
does not resolve redistribution rights. Keep the candidate artifact withheld until rights approval.
Apply the same review to the production model and all derived artifacts.

The existing `.gitignore` was inspected and the Stage 9 report says it excludes experimental models,
datasets, environment files and sensitive local reports. Because this folder has no Git metadata,
the ignore rules were not exercised with `git check-ignore`; do not treat them as verified.

## Release status

| Check | Status |
|---|---|
| Git repository/remotes/history | **NOT VERIFIED — no `.git` directory** |
| Ignore patterns reviewed | Yes, but effective behavior not tested |
| Model/data redistribution rights | **BLOCKED / unresolved** |
| Candidate compatibility warning | **OPEN** |
| Selection rationale | **UNRESOLVED** |
| Independent real-world email evaluation | **ABSENT** |
| Production API/frontend integration | **Not performed** |
| Push/publication | **Not performed** |

No publication, repository initialization, staging, or push is authorized by this checklist.
