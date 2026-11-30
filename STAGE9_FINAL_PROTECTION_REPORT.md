# Stage 9 Final Protection Report

## Verification summary

- A pre-implementation SHA-256 baseline covered **128 existing project files**.
- After implementation, documentation and tests, there are **130 existing/new project files before
  the four Stage 9 reports**; the four requested reports bring the expected total to **134**.
- The only baseline files changed were the eight listed below. Two non-report files were added
  before the four reports. No baseline file was deleted.
- The protected models, thresholds, raw/processed datasets and splits, production API, and frontend
  all match their pre-change hashes.
- A post-change hash manifest was also recorded outside the project. It is not a public project file.

## Stage 8A test-hash discrepancy

Before Stage 9 edits, the existing Stage 6 test file had SHA-256
`91737f4639c64bf80e5e3dd5be802be5a54f6f8817f234cf6a06ba1b12c90ce7`. This matched the
machine-readable `stage8a_hash_after.json`; the Stage 8A narrative protection report instead listed
`801eb0609ccb3722e71646307b9c91aeda00360a06face737ec0676ebdc595b8`. No file was restored from
either value. The Stage 6 test file was later changed only to update the assertion for corrected
selection metadata. Its current SHA-256 is
`335450cd4ea103b9dc4f1df2aee7f9f4c038b63d7dfdd6184c321272274b5b24`.

## Modified and added implementation/documentation files

| Path | Pre-change SHA-256 | Current SHA-256 |
|---|---|---|
| `.gitignore` | `e7b619cc88adf74fd5f56852ae16a0f02875bbfe9e09ff2eeef7e67570868859` | `a80eff771945d33eec7adeaf4c52f98ffd8a147346a375c5083bf163326230a0` |
| `README.md` | `97713cb32aad2da6bee4a089cc4cf3b3a65cdfe127f428c03bfeaa2887ef94a5` | `274caca088575c6f1a4cfd90c36ce6178cf542be4cad1b73e1d88c032dee0888` |
| `experimental_integration/linear_svm_candidate/inference/predictor.py` | `f22616d07b2e1a7fad4366d9649fbe7edd82dc6a4d332080eb454b475ce0b820` | `97e744c162854eb42cf2e5646b4113f32e74b98fa2d65c09de76e504ab33d063` |
| `experimental_integration/message_analysis_agent/agent.py` | `9ca1c00691d133d5e882f354effac72b8d31cd95535aaa343541336190069bb2` | `915f12798c60fa9c0713a298a9afe268cd9a3532b7df8daf812e68f8a78b2cb5` |
| `experimental_integration/message_analysis_agent/evidence.py` | `8950828d693d6019ed3a473cca91ef24d98251bb1fc4430db71887b0e8c3d21c` | `9aa15371553c73ed0f958a1d2af62b49b5543dc088f748a0519be62bf3699618` |
| `experimental_integration/message_analysis_agent/tests/test_message_analysis_agent.py` | `91737f4639c64bf80e5e3dd5be802be5a54f6f8817f234cf6a06ba1b12c90ce7` | `335450cd4ea103b9dc4f1df2aee7f9f4c038b63d7dfdd6184c321272274b5b24` |
| `experimental_integration/message_analysis_agent/documentation/ARCHITECTURE.md` | `086803cfdaf01ff973c18798f093d24b9821ebfb703c959d5edb70bcc707a1a2` | `e766c2f00436d062e9a496ceb9df902f6723fcf82be6c05f952f15af3f9d2427` |
| `experimental_integration/message_analysis_agent/documentation/INTEGRATION_DOCUMENTATION.md` | `bde1797154fcf22d923fd9c04d8954056f0fa36380aa5d4e227cca5237dd3d96` | `0e73df39e5883b01c8407af27cd76c5d9bfc03f96c6aac605e5e1268b83ad422` |

Added files:

| Path | Current SHA-256 |
|---|---|
| `experimental_integration/message_analysis_agent/README.md` | `9b3176c9a77375354d78332090118c41c4ba5b51e0766b90dc0966c98e0a244f` |
| `experimental_integration/message_analysis_agent/tests/test_stage9_regressions.py` | `4cf1e520d558e237b048b5f83cc6f41275dfad26f558562b05af84a4feb261c8` |
| Four `STAGE9_FINAL_*.md` reports | Created for this stage; see the report files themselves. |

The unchanged Stage 5 adapter and preprocessing hashes are respectively
`291580ae7349f6980b99d8b023d0a55ca0ae1799c2bfa3526cbbbc238433867c` and
`5772dd2ec3b4c701013c0628753e9c881ef40f5ddfb2a619771545a849230c53`. The Stage 5 completion,
integration, test, compatibility and protection records were unchanged.

## Protected model and threshold hashes

| Protected artifact | SHA-256 | Result |
|---|---|---|
| `models/experiments/stage4d_20261129/linear_svm.joblib` | `9b1c27a67f834e611cee06156dfd2b5f0cab5d81517c2d505444d4ac7cd55e50` | Unchanged |
| `models/experiments/stage4d_20261129/logistic_regression_baseline.joblib` | `3a60feeb2bf61283aae366e5d180388c9f75f2e7efcad4b1c20a8f0f997003f2` | Unchanged |
| `models/experiments/stage4d_20261129/multinomial_naive_bayes.joblib` | `f61b2a0fbb31053846993e293bb0f644de00075cfcf72217908a6b2c198105e4` | Unchanged |
| `models/experiments/stage4d_20261129/random_forest.joblib` | `227a05afe81e31581ad058c088ed98418601d2c8e1646053517cc67bb7ff0ee4` | Unchanged |
| `models/phishguard_pipeline.joblib` | `3089a61bf262354874b277ac607ec08f82fe46f622d47f46b8ca7ae2299abb5e` | Unchanged |
| `models/thresholds.json` | `395d5aa3eb1b418c5f51ff9bf0ebe3badffb97209cf0b62f09981e121ab3816f` | Unchanged |

The candidate's `FROZEN_THRESHOLD` remains `0.1456`; enforcement code changed, but the numeric
threshold and model artifacts did not.

## Dataset and split hashes

| Path | SHA-256 | Result |
|---|---|---|
| `data/raw/email/Nazario.csv` | `b8fbc4158fbdfaff1ed98584c43d72e283c6352d7ade4d457d34c1d79488d184` | Unchanged |
| `data/raw/email/SpamAssasin.csv` | `3bfe8f8abff89f69a98456be50413c2fcb20a476141116dd84ee1507b980c00e` | Unchanged |
| `data/raw/sms_mendeley/Dataset_5971.csv` | `649844f1c62a6b27e145eaf17a65f7010c56c390e11a794ea8329993a05ba71e` | Unchanged |
| `data/raw/sms_mendeley_old` | `5aab6c8b71122d500b572c8b3812327ff29904e62ea8b7a7a51921d6f5b24711` | Unchanged |
| `data/processed/all_labelled.csv` | `e5b502be1bc7fd3d6d24965e6820155828bea369ebeb9d94e086b2202e3a408c` | Unchanged |
| `data/processed/training_data.csv` | `f4c984fc2e0d81c526f336d6670a312639bd53c90321dccc00f5ba0ee84eb23a` | Unchanged |
| `data/processed/train_set.csv` | `cd5293b64e515ef53d671e77f95682942baa7eee2cc4d18c70cbcca2a5e4c4fd` | Unchanged |
| `data/processed/validation_set.csv` | `b975b8ddde1ebc3c9f46cdb6ebc3acca51051a34ba49cc1f3b60feb74dc6ddf7` | Unchanged |
| `data/processed/test_set.csv` | `0acd30cb6b86728e3b1f29fcaea73bd131dcf7ccd1c72c8bc8216e097a4d4564` | Unchanged |

Dataset records were not inspected, parsed, copied, downloaded, or evaluated during Stage 9; the
dataset files were only streamed for SHA-256 hashing and were not modified.

## Production boundary hashes

| Path | SHA-256 | Result |
|---|---|---|
| `api.py` | `f0c763da6dc1a2b3f340066230de8947da5f20192e46abfd72ce095df21daf30` | Unchanged |
| `src/analysis.py` | `ab474005838fc2a24fc6126cb935f985ff5a9a10426f0378ba50c443213c8d74` | Unchanged |
| `src/phishing_detector.py` | `f33cd12cf2e64647ba0d5b336461fbd85037ee1d198ab8d013453a294375ddcf` | Unchanged |
| `web/src/api.js` | `68859a4388a3cac916589b90e89a792eb9c3c36c84b13b3d8ea4e521aaff1b63` | Unchanged |
| `web/src/App.jsx` | `5c6e4e173aa10de0f78fbace5997ac9eb2519c76d74b391f880c6f5f0f2de465` | Unchanged |
| `web/src/components/Composer.jsx` | `4d2c7fee30d2be5782ca8b30d80124c4d26d0072fbb9f56c322509c8d83771c9` | Unchanged |
| `web/src/components/Gauge.jsx` | `df0ecd4135ad570dc57f6cc533eaa3efccc64cd9b5e697b680bd6e05b3681b59` | Unchanged |
| `web/src/components/Header.jsx` | `64d39290398d577c074cecc55e305023ba41310cf9cf565c7d42a4cc4d08c0ae` | Unchanged |
| `web/src/components/HowItWorks.jsx` | `1075e9914df8cfa3edd0cc406ddcd8b287eb549f317a0bbbbf4c2df85fd9053b` | Unchanged |
| `web/src/components/Mark.jsx` | `4e8b7602b2cd284e404a2c2757acd88553d2d83f71ce2e68b63dcd4a7b367040` | Unchanged |
| `web/src/components/ResultPanel.jsx` | `882ad97e24da9944fb2d7a64f6073b09589d8578d80e871b05e6e2c057135671` | Unchanged |
| `web/src/hooks.js` | `71a6a9ecc34566424112f75e841eac46d363b3822fb22099a7d9fefe501f7d40` | Unchanged |
| `web/src/main.jsx` | `2b3bcf4ef87cd5a9140d3508b9abcd1eab2048d8c174436c2c7f9b5de152754f` | Unchanged |
| `web/src/styles.css` | `6923e63a4377ee56afdd7b540b1a8fef17a56aa337ac25a10290d62cd97e88e7` | Unchanged |

## Other checks

- `.gitignore`, README files and new Stage 9 documentation were scanned for personal Windows/session
  paths and common credential patterns; no matches were found in the scanned public documentation.
- The two unchanged historical local reports containing personal paths are explicitly ignored by
  `.gitignore`.
- The ignore patterns were reviewed directly. `git check-ignore` could not run because the project
  directory has no `.git` metadata, so effective Git ignore behavior was not verified in a
  repository.
- No external network or message-transmission code was added. Existing URL analysis remains local.
- The project has no `.git` directory, so Git status/diff and remote configuration could not be
  verified. Hash comparison found no unexpected changes or deletions.
- No dataset download, model training, threshold tuning, dependency installation, production
  integration, or GitHub push occurred.
