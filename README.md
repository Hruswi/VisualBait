# PhishGuard AI

**NLP-Powered Email and SMS Phishing Detection**

VisualBait / PhishGuard AI analyses email and SMS text locally and estimates whether it is
**phishing** or **legitimate**. The browser interface uses the isolated Message Analysis Agent and
its calibrated Linear SVM candidate. The existing production Logistic Regression endpoint remains
available separately and is not replaced by the agent.

> PhishGuard AI is an educational phishing-detection tool. Predictions are automated estimates and
> should not be treated as proof that a message is safe or malicious.

Training datasets and model artifacts are not included. Dataset and derived-model rights remain
under review; public availability or a host-selected license is not by itself permission to
redistribute email records or trained artifacts. Do not acquire or use a dataset unless its
applicable terms authorize the intended purpose. See [section 8](#8-datasets-and-licensing) for
source and label limitations.

---

## 1. Project overview

You paste a message into the app (or let it analyse as you type). The app then shows:

- the **model prediction** (potential phishing or legitimate),
- the **model score** (0 = legitimate, 1 = phishing) on an animated **risk dial**,
- an overall **risk level** (Low, Medium or High),
- the message with **suspicious phrases highlighted**,
- a **URL analysis** table with structural warning signs,
- a plain-language **explanation** and **recommended next steps**.

Everything runs locally on your computer. No paid services, API keys or internet lookups are used,
and links in your message are **never opened or resolved**.

## 2. Problem statement

Phishing messages trick people into clicking malicious links, sharing passwords or one-time
passwords (OTPs), or paying money. They often use urgent language ("your account will be blocked"),
fake rewards and disguised links. Checking every message by hand is hard, so this project explores
how well a simple, transparent NLP model can flag likely phishing text.

## 3. Objectives

1. Build a clean, honestly-labelled dataset of phishing and legitimate emails and SMS messages.
2. Preprocess text consistently for training and prediction.
3. Train a TF-IDF + Logistic Regression classifier and evaluate it on held-out data.
4. Add explainable indicators: suspicious phrases and URL structure checks.
5. Combine them into an understandable risk level with safety advice.
6. Present everything in a clear, interactive web interface.

## 4. Features

| Feature | How it works |
|---|---|
| Email and SMS analysis | One interface. Emails use an optional subject plus the body. |
| ML classification | The browser interface uses the isolated calibrated Linear SVM candidate; the separate production API retains TF-IDF + Logistic Regression. |
| Agent score | Calibrated SVM score from 0 to 1, used with the frozen `0.1456` threshold; not a guaranteed probability or complete risk score. |
| Uncertain decisions | Scores within the configured margin of the classification threshold are presented as inconclusive; the existing threshold-based label remains available for compatibility. |
| Risk score | An additive evidence score from 0 to 100 combining model-score bands, uncertainty, contextual/social-engineering indicators, suspicious phrases and URL structure. |
| Risk level | Low / Medium / High / Critical, based on the combined evidence score. |
| Suspicious phrases | Editable list in `config/suspicious_phrases.json`, highlighted in the message. |
| URL analysis | Structure only: IP addresses, shorteners, long URLs, `@` tricks, many subdomains, look-alike characters, official-sounding words. |
| Explanation and advice | Generated from what was actually found. Nothing is invented. |
| Clear error handling | Empty input, text with no words, malformed URLs and a missing model are all handled. |
| Live analysis | Optionally re-analyses about half a second after you stop typing. |
| Risk dial | The existing interface displays the model score and model thresholds; the API's evidence-based risk score is separate. |
| Message scan | A scan line sweeps the message and suspicious phrases light up as it passes. |
| Examples | Five demo messages that type themselves in and get analysed. |
| Light and dark themes | Follows the computer's setting, with a switch; the choice is remembered. |

## 5. Technology stack

| Purpose | Tool |
|---|---|
| Language | Python 3.12 |
| Web server / API | FastAPI, served by Uvicorn |
| Web interface | React 19, built with Vite 6 (needs Node.js 20 or newer) |
| Typeface | Schibsted Grotesk, bundled with the app (no font is downloaded at run time) |
| Data handling | Pandas, NumPy |
| Text features | scikit-learn `TfidfVectorizer` |
| Classifier | scikit-learn `LogisticRegression` |
| Evaluation | scikit-learn metrics, Matplotlib (confusion matrix image) |
| Saving the model | Joblib |
| Tests | pytest (including FastAPI's test client for the API) |

**Why NLTK is not used:** the brief allowed NLTK "where appropriate". Its usual steps (removing
stop-words, stemming) would delete phrases such as "your account" that are useful for detecting
phishing, so the simpler preprocessing in `src/preprocessing.py` was preferred and one dependency
was avoided.

**Why FastAPI and React:** the first version used Streamlit, which re-runs the whole script on
every click and leaves little room for animation or live feedback. The interface was rebuilt as a
small React app talking to a FastAPI server, so it can analyse while you type, animate the risk
dial and the message scan, and switch themes smoothly. All the analysis still happens in the same
Python code.

## 6. System workflow

```
Raw datasets ──> prepare_data.py ──> training_data.csv
                                          │
                                          ▼
                     train_model.py: 70/15/15 split ──> TF-IDF + Logistic Regression
                                          │                 (fitted on train only)
                                          ├──> thresholds chosen on validation set
                                          ▼
                     evaluate_model.py: metrics on train / validation / test (overall, email, SMS)

User message ──> React page (web/) ──> POST /api/message-agent/analyse (api.py)
                              └─> IsolatedMessageAnalysisAgent (Linear SVM, threshold 0.1456)

Production API clients ──> POST /api/analyse (api.py) ──> src/analysis.py
                              ├─ phishing_detector.py  (trained model -> prediction + score)
                              ├─ suspicious_phrases.py (phrase list -> matches + highlighting)
                              ├─ url_analyzer.py       (URL structure -> warnings)
                              └─ risk_assessment.py    (risk level + explanation + advice)
```

## 7. Project structure

```
PhishGuard-AI/
├── api.py                  FastAPI server: the JSON API and the built interface
├── prepare_data.py         Load, clean, de-duplicate and combine the datasets
├── train_model.py          Split data, train the model, choose risk thresholds
├── evaluate_model.py       Metrics, confusion matrices and reports
├── requirements.txt        Exact package versions
├── pytest.ini              Test settings
├── web/                    React interface (Vite project)
│   ├── src/App.jsx             Form state, live analysis, examples
│   ├── src/components/         Header, composer, risk dial, results, "How it works"
│   ├── src/styles.css          Both themes, layout and animations
│   └── dist/                   Built files served by api.py (created by npm run build)
├── config/
│   ├── datasets.json           Dataset paths, column names, label mappings
│   ├── settings.json           Seed, split sizes, risk and URL settings
│   ├── suspicious_phrases.json Editable phrase list
│   └── examples.json           The five demo messages shown in the app
├── src/
│   ├── config.py               All file paths (built with pathlib)
│   ├── preprocessing.py        Shared text cleaning
│   ├── phishing_detector.py    Loads the model and predicts
│   ├── url_analyzer.py         URL extraction and structure checks
│   ├── suspicious_phrases.py   Phrase detection and safe highlighting
│   ├── risk_assessment.py      Risk level, explanation, recommendations
│   └── analysis.py             Runs all checks for one message (used by api.py)
├── data/raw/               Downloaded datasets (not committed to Git)
├── data/processed/         Cleaned data and splits (created by the scripts)
├── models/                 Trained model + thresholds (created by train_model.py)
├── reports/                Evaluation results (created by evaluate_model.py)
└── tests/                  Automated tests
```

## 8. Datasets and licensing

The datasets are **not included** in this repository. Download them yourself (see section 12).

| Dataset | Used for | Licence |
|---|---|---|
| [SMS Phishing Dataset for Machine Learning and Pattern Recognition](https://data.mendeley.com/datasets/f45bkkt8pr/1) (Mishra & Soni, Mendeley Data, 2022, DOI 10.17632/f45bkkt8pr.1) | SMS | CC BY 4.0 |
| [Phishing Email Dataset](https://www.kaggle.com/datasets/naserabdullahalam/phishing-email-dataset) (Al-Subaiey et al., Kaggle, 2024): **only** `Nazario.csv` and `SpamAssasin.csv` | Email | CC BY-SA 4.0 (as listed on Kaggle) |

If you use these datasets, cite the original authors as requested on the dataset pages.
The Kaggle page lists CC BY-SA 4.0, but that listing alone does not independently verify rights
in the underlying email content or authorize redistribution of derived model artifacts. Review
the source terms and rights before publishing either the data or a model trained on it.

### How labels were mapped

| Source | Original label | Used as |
|---|---|---|
| Mendeley SMS | `ham` | legitimate |
| Mendeley SMS | `smishing` (any letter case) | phishing |
| Mendeley SMS | `spam` | **excluded** from training |
| Nazario.csv | `1` (all rows are phishing) | phishing |
| SpamAssasin.csv | `0` (ham) | legitimate |
| SpamAssasin.csv | `1` (generic spam: adverts, etc.) | **excluded** from training |

**Spam is not phishing.** Advertising spam is not the same as phishing, so it is kept in
`data/processed/all_labelled.csv` for reference but left out of the binary training data. Any
label not listed in `config/datasets.json` is dropped, never assumed to be legitimate.

The Kaggle dataset's combined file `phishing_email.csv` was **not used**, because its own
description calls the positive label "spam (phishing)", so it mixes spam into the phishing class.

### Cleaning steps (`prepare_data.py`)

1. Remove empty messages.
2. Remove exact duplicates (judged on the cleaned text).
3. Remove **near-duplicates**: messages that differ only in numbers, links or punctuation, such
   as the same scam template with different phone numbers. This stops the same template from
   appearing in both the training and test sets.
4. If the same text appears with two different labels, every copy is dropped.
5. Remove **collection artifacts**: the Nazario corpus contains its collector's email address
   in many emails, and SpamAssassin emails contain the year 2002. An early
   version of the model learned these as "phishing" and "legitimate" clues, which is leakage, so
   they are removed through `remove_patterns` in `config/datasets.json`.

Result (run on 2026-10-23): 10,835 training messages:

| Channel | Legitimate | Phishing |
|---|---|---|
| Email | 4,075 | 1,524 |
| SMS | 4,827 | 409 |

### Known dataset limitations

- **Different sources and years for email.** Legitimate emails come from the SpamAssassin corpus
  (2002, many technical mailing lists), while phishing emails come from the Nazario corpus (about
  2016–2022). The model can partly learn "old mailing-list style vs. modern style" instead of
  "phishing vs. not phishing". Email test scores are therefore probably **more optimistic** than
  real-world performance.
- **"Smishing" is broad** in the SMS dataset: it includes prize and premium-rate call scams as well
  as credential theft. The authors' boundary between spam and smishing is also fuzzy: 34 messages
  appear with both labels (they were dropped).
- The SMS text was collected from screenshots and converted to text (OCR), so it contains typos.
- Much of the legitimate SMS text is short, informal personal chat ("ok lor", "see you"), so
  legitimate business or bank SMS messages are under-represented.

## 9. Installation (Windows)

1. Install **Python 3.12** from [python.org](https://www.python.org/downloads/) and tick
   "Add Python to PATH". Check it in a new terminal:
   ```
   python --version
   ```
2. Install **Node.js 20 or newer** (the LTS version) from [nodejs.org](https://nodejs.org/). It is
   only needed to build the web interface. Check it:
   ```
   node --version
   ```
3. Open the project folder in a terminal (PowerShell or Command Prompt):
   ```
   cd path\to\PhishGuard-AI
   ```

## 10. Virtual environment setup

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

If PowerShell blocks `activate`, run this once and try again:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use Command Prompt instead.

Then build the web interface once (this downloads React and Vite into `web/node_modules`):

```
cd web
npm install
npm run build
cd ..
```

Run `npm run build` again whenever you change anything in `web/src`.

## 11. Configuration

- `config/datasets.json`: dataset file paths, column names, label mappings and artifact patterns.
- `config/settings.json`: random seed, split sizes, classification threshold and uncertainty
  margin, risk targets, borderline margin, URL settings (shortener list, length limits).
- `config/suspicious_phrases.json`: the phrase list. Add or remove phrases freely.
- `config/examples.json`: the demo messages shown under "Try an example".

The production Logistic Regression threshold in `config/settings.json` is separate from the
experimental Message Analysis Agent threshold (`0.1456`), which is frozen in its candidate code.
Do not change either threshold as part of repository preparation.

**Changing the production classification threshold requires retraining.** `classification_threshold` in
`config/settings.json` is read by `train_model.py`, which uses it to pick the risk thresholds and
saves all three values to `models/thresholds.json`. The app and `evaluate_model.py` read only
`models/thresholds.json`, so after changing the value run `python train_model.py` and then
`python evaluate_model.py`. Editing `models/thresholds.json` by hand is not recommended.
- `classification_uncertainty_margin` in `config/settings.json` controls when the API presents
  an **Inconclusive** decision. It is a score-distance policy, not calibrated confidence or a
  validation-derived performance measure; it does not change the stored model or risk calculation.
- `config/suspicious_phrases.json`: the phrase list. Add or remove phrases freely.

## 12. Dataset placement

No datasets are included in this repository. Do not download, copy, or process the historical
sources listed in `config/datasets.json` unless their current terms and your intended use have
been reviewed and authorized. Independent evaluation sources, including Avocado (LDC2015T03),
remain **NOT APPROVED FOR COLLECTION**. If separately authorized data is available, place it only
in the configured local paths and protect it from Git; do not commit records or splits.

## 13. Prepare the data

```
python prepare_data.py
```
This prints the number of messages in each class and writes `data/processed/training_data.csv`.
If a file is missing, it prints which one and where to download it.

## 14. Train the model

```
python train_model.py
```
This splits the data 70% train / 15% validation / 15% test (stratified by label **and** channel,
random seed 42), fits the vectorizer and classifier on the **training set only**, chooses the risk
thresholds on the **validation set**, and saves:
- `models/phishguard_pipeline.joblib`: the trained pipeline (preprocessing + TF-IDF + classifier)
- `models/thresholds.json`: classification and risk thresholds

You only need to train once. The app loads the saved model.

The production model and threshold file are intentionally excluded from the prepared repository
inventory pending rights and redistribution review. The application cannot perform model
inference until an authorized production artifact and its matching threshold configuration are
obtained through an approved route and placed at the paths configured in `src/config.py`. No model
download mechanism or fallback is provided. Do not retrain or redistribute artifacts unless you
have authorization for the source data and the resulting model.

## 15. Evaluate the model

```
python evaluate_model.py
```
This writes `reports/evaluation.json`, `reports/evaluation_summary.md` and
`reports/confusion_matrix_test.png`.

### Results (actual output, run on 2026-10-23)

Only the **test** rows describe performance on unseen data. Phishing is the positive class.

| Split | Group | Messages (phishing) | Precision | Recall | F1 | False positives | False negatives |
|---|---|---|---|---|---|---|---|
| Train | Overall | 7,583 (1,353) | 0.981 | 0.999 | 0.990 | 26 | 1 |
| Validation | Overall | 1,626 (290) | 0.959 | 0.966 | 0.962 | 12 | 10 |
| **Test** | **Overall** | 1,626 (290) | **0.966** | **0.966** | **0.966** | 10 | 10 |
| **Test** | **Email** | 841 (229) | **0.991** | **0.983** | **0.987** | 2 | 4 |
| **Test** | **SMS** | 785 (61) | **0.873** | **0.902** | **0.887** | 8 | 6 |

How to read these results:
- **SMS is harder than email** for this model, and the SMS test set has only 61 phishing messages,
  so a few mistakes change the numbers a lot.
- **Email results are likely inflated** by the source and time-period differences described in
  section 8.
- These numbers describe these datasets only. They are **not proof of real-world accuracy**.
- Your numbers should match if you use the same data, versions and seed. The latest results are
  always in `reports/evaluation_summary.md`.

### Is the model score a probability?

No calibration step was applied, so the app calls it a **model score**. `evaluate_model.py`
compares scores with the actual phishing rate on the validation set (see the summary file).
Scores are roughly in line, but not exact (e.g. messages scoring 0.6–0.8 were phishing 94% of
the time).

## 16. Run the tests

```
python -m pytest -q
```
The historical root suite was reported as 122 tests when this documentation was first written.
Stage 9 later reported 233 passing tests across production and experimental suites; Stage 10
reported 66 passing tests across the isolated Stage 5 candidate and Stage 6 agent under Python
3.11.5. The Stage 10 Python 3.12 smoke test was not a full pytest run and emitted an artifact
version warning. Check the stage reports for exact environments and scope. Tests requiring real
model artifacts cannot run from a source-only checkout until authorized matching artifacts are
provisioned locally.
The ML model's predictions are tested separately from the rule-based checks, and no test assumes
that a keyword alone makes a message phishing.

## 17. Launch the local Message Analysis Agent

From PowerShell, in the project root, build the existing interface (Node.js 20+ is required):

```
Push-Location .\web
npm ci
npm run build
Pop-Location
```

Start the backend using the existing project virtual environment:

```
.\.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Open the interface at **http://127.0.0.1:8000**. Open the API documentation at
**http://127.0.0.1:8000/api/docs**. Choose Email or SMS, enter the optional email subject and
message, then select **Analyse Message** (or leave live analysis enabled). Stop the backend with
`Ctrl + C`.

If port 8000 is already in use, start it with `--port 8765` instead and open
**http://127.0.0.1:8765** (API docs: **http://127.0.0.1:8765/api/docs**).

The interface calls `/api/message-agent/analyse` and requires the authorized local candidate
artifact at `models/experiments/stage4d_20261129/linear_svm.joblib`. Its threshold remains frozen
at `0.1456`. The existing production `/api/analyse` route is unchanged and continues to use the
production Logistic Regression model. The candidate artifact records scikit-learn 1.9.0; this
environment uses 1.9.1, so loading may emit an `InconsistentVersionWarning`. Do not suppress the
warning or resave the artifact. The interface does not send message contents to external services
or open/resolve URLs.

For frontend development with Vite, keep the backend running in one terminal and run
`npm run dev` inside `web/` in another; open **http://localhost:5173**. The existing Vite proxy
forwards `/api` requests to the local backend.

**Developing the interface** (optional, live reload): run the server above in one terminal, and in
a second terminal run `cd web` then `npm run dev`, and open http://localhost:5173. The development
page forwards its API calls to the server on port 8000.

### Local run requirements (Windows)

The repository does not include either production or experimental model artifacts. Before running
inference, obtain the matching artifact and configuration through an authorized, controlled route.
The production application expects `models/phishguard_pipeline.joblib` and
`models/thresholds.json`; the isolated Message Analysis Agent expects
`models/experiments/stage4d_20261129/linear_svm.joblib`. These files are excluded from Git.
Do not substitute one classifier for another or use an unverified artifact.

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
cd web
npm install
npm run build
cd ..
# Start only after the required authorized production model and threshold files are installed.
python -m uvicorn api:app --port 8000
```

Then open http://localhost:8000.

### Full command sequence (Windows)

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python prepare_data.py
python train_model.py
python evaluate_model.py
cd web
npm install
npm run build
cd ..
python -m pytest -q
python -m uvicorn api:app --port 8000
```

## 18. Example inputs for demonstration

These are made-up examples for demonstrating the app, not training data. The results below are
historical outputs from the production Logistic Regression application on 2026-10-23; they are not
predictions or evaluation claims for the isolated Message Analysis Agent now used by the interface.

All five are built into the app: click one under **"Try an example"** and it types itself in and
gets analysed. You can also open one directly by address, which is handy for a demo:
`http://localhost:8000/?example=suspended-email` (other keys: `slides-email`, `kyc-sms`,
`late-sms`, `otp-sms`).

| Type | Message | Result |
|---|---|---|
| Email | Subject: *Action required: account suspended*. Body: *Your account has been suspended due to unusual login activity. Click here to verify your account within 24 hours: http://secure-login.example-bank.co/verify* | Potential phishing, score 0.9963, **High** risk; 6 phrases; URL flagged for "login, secure" |
| Email | Subject: *Slides for Thursday*. Body: *Hi team, the slides for Thursday's review are on the shared drive. Let me know if anything is missing. Thanks, Priya* | Legitimate, score 0.1785, **Low** risk |
| SMS | *Dear customer, your KYC is pending. Update your KYC now at bit.ly/kyc-upd8 or your account will be blocked.* | Potential phishing, score 0.9708, **High** risk; URL shortener flagged |
| SMS | *Running 10 mins late, order me a coffee pls* | Legitimate, score 0.0898, **Low** risk |
| SMS | *Your OTP for login is 482913. Do not share it with anyone.* | Legitimate (use caution), score 0.4253, **Medium** risk: not phishing, but in the Medium-risk range (a known weakness, see section 20) |

## 19. Understanding the production Logistic Regression metrics and risk level

This section describes the separate production `/api/analyse` endpoint and its Logistic Regression
model. It does not describe the isolated Message Analysis Agent used by the browser interface.

- **Precision (phishing):** of the messages flagged as phishing, how many really were phishing.
- **Recall (phishing):** of all real phishing messages, how many were caught.
- **F1-score:** a single number that balances precision and recall.
- **Accuracy:** share of all messages classified correctly. This can look high even for a poor
  model, because most messages are legitimate.
- **Confusion matrix:** a 2×2 table of true/false positives and negatives.

**False positive vs. false negative**
- A **false positive** is a legitimate message flagged as phishing. It is annoying, and the user may
  start ignoring warnings.
- A **false negative** is a phishing message marked legitimate. It is more dangerous, because the user may
  trust it. This is why phishing **recall** matters so much.

**Model and risk thresholds** (the classification and risk thresholds are saved in
`models/thresholds.json`):

| Threshold | Value | Decides |
|---|---|---|
| Classification | 0.5000 | Prediction: phishing if score ≥ 0.5000, otherwise legitimate |
| Medium risk | 0.2886 | Risk is at least Medium from this score |
| High risk | 0.6006 | Risk is High from this score |

Separately, `classification_uncertainty_margin` in `config/settings.json` marks scores within
0.05 of the classification threshold as **Inconclusive**. The API retains the original
threshold-based `prediction.label` and adds a separate `prediction.decision`; the score remains
uncalibrated and the margin is not a confidence probability. Uncertainty also adds a small,
documented contribution to the overall risk score.

The two risk thresholds were chosen on the validation set: the Medium threshold catches at least
99% of validation phishing messages (99.3%), and at the High threshold at least 98% of flagged
validation messages were phishing (98.6%).

The app shows scores with 4 decimals, cut off rather than rounded (0.49996 shows as 0.4999), so a
displayed score never appears to cross a threshold it has not reached. All decisions use the
original, unrounded score.

**Evidence-based risk scoring:**
1. The model score contributes **0–19** points below the Medium threshold, **20–29** from
   Medium to the classification threshold, **30–39** from the classification threshold to High,
   and **40–42** from the High threshold upward. It remains separate from the displayed model score.
2. A score within the configured classification-uncertainty margin adds **4 points** and cannot
   result in Low risk. The canonical verdict is Inconclusive when this margin applies.
3. Context indicators and suspicious phrases share evidence families (for example, account urgency
   or credential requests); only the strongest finding in each family scores. Their combined
   contribution is capped at **30 points**. Family weights are: credential request **24**,
   payment **20**, account threat/emotional pressure **18**, authority/action **15**,
   account verification/reward **12**, call-to-action **8**, urgency **6**, and other matched
   phrase/context category **5**.
4. URL warning codes have different severities. Only the strongest warning per unique URL scores,
   and URL contributions are capped at **20 points**. URL warning weights range from **5** for an
   official-sounding hostname to **24** for a user-info destination trick; IP/mixed-script hosts
   score **20**, lookalike domains/external redirects **18**, shorteners/suspicious paths **16**,
   encoding warnings **8–16**, and lesser structure warnings **8–12**. A warning without structured
   details contributes **18**; an unrecognized detail code contributes **15**. HTTPS does not add
   legitimacy evidence; HTTP alone adds no phishing evidence.
5. Evidence contributions are capped at **50 points**. Overall levels are **Low: 0–19**,
   **Medium: 20–39**, **High: 40–64**, and **Critical: 65–100**. A lone low-severity phrase is
   not enough to call a message phishing.
6. API verdict categories are **Phishing**, **Legitimate**, **Suspicious**, and **Inconclusive**.
   Suspicious evidence does not itself prove the sender or message is malicious. A Low score with
   an unavailable evidence source is Inconclusive, not Legitimate.

The API keeps the existing `prediction.score`, `risk.level`, `risk.model_level`,
`risk.raised_by_indicators`, explanation and recommendation fields. It adds `risk.score`,
scored evidence and an explicit verdict category. The model score is not a calibrated probability;
the combined risk score is a rule-based prioritization measure, not a statistical likelihood.

## 20. Limitations

- The model only knows patterns in its training data. New scam styles, other languages and
  very short messages may be misclassified.
- Email test results are likely optimistic because of the source and time-period gap (section 8).
- Genuine messages that resemble scams (for example, real bank OTP or delivery messages) can be
  flagged as risky.
- Only the message text is analysed. Sender addresses, email headers and attachments are not.
- URL checks look at structure only. There is no domain reputation lookup, so a clean-looking
  malicious link will not be flagged, and some legitimate links (e.g. `accounts.example.com`) will
  get a warning.
- The suspicious-phrase list is short and in English only.
- The score is not a calibrated probability.

## 21. Future improvements

- Use a more recent, independently labelled legitimate-email corpus to reduce source bias.
- Probability calibration (e.g. scikit-learn `CalibratedClassifierCV`) validated on held-out data.
- Show which words pushed the score up or down (the model's top weighted terms for the message).
- Support more languages, including Indian-language SMS.
- Analyse sender details and email headers when available.
- Optional, privacy-respecting URL reputation checks.

## Privacy and safety

- The app never opens, visits or sends submitted URLs anywhere.
- Message content is not saved or logged. HTML inside a message is shown as plain text and never executed.
- Raw and processed datasets and experimental model artifacts are excluded from Git (`.gitignore`).
- The production model and thresholds are explicitly allowlisted; confirm their redistribution rights
  before creating a public release.

## 22. Experimental Message Analysis Agent

The Stage 5 Linear SVM candidate and Stage 6 Message Analysis Agent are isolated prototypes under
[`experimental_integration/message_analysis_agent/`](./experimental_integration/message_analysis_agent/).
They are not registered with the production API or frontend and do not replace the production
Logistic Regression model or its `0.5` threshold. The experimental candidate uses its own frozen
`0.1456` threshold.

The candidate artifact is intentionally excluded from Git while rights and privacy review remains
unresolved. Its current size is approximately 3.15 MB, below GitHub's 100 MB per-file limit, so
Git LFS would not solve a size problem. Do not publish it directly or through another channel until
redistribution rights are confirmed. The raw datasets are not included.

The agent reports model terms separately from heuristic context, phrase and URL evidence. Weighted
terms and heuristic indicators are not proof of malicious intent. It does not open or resolve URLs,
send message content to external services, or execute attachments. The model-selection rationale
remains unresolved; the held-out Stage 4E test was not used for model selection. Existing test
metrics are benchmark results, not independent real-world or email-only accuracy claims.

See the [agent README](./experimental_integration/message_analysis_agent/README.md) for the input
contract, output, local test command, artifact requirements and limitations. Stage 9 implementation,
test, protection and GitHub-readiness records are listed in the four `STAGE9_FINAL_*.md` reports.
Stage 10 documents the declared-runtime smoke test, model-selection provenance gap, remaining
research and security limitations, and release blockers. The smoke test loaded and inferred with
the candidate under the pinned scikit-learn version, but emitted version warnings because the
artifact records scikit-learn 1.9.0 rather than the declared 1.9.1; compatibility is not fully
cleared.

- [Stage 9 implementation report](./STAGE9_FINAL_IMPLEMENTATION_REPORT.md)
- [Stage 9 test report](./STAGE9_FINAL_TEST_REPORT.md)
- [Stage 9 protection report](./STAGE9_FINAL_PROTECTION_REPORT.md)
- [Stage 9 GitHub-readiness report](./STAGE9_GITHUB_READINESS_REPORT.md)
- [Stage 10 technical completion report](./STAGE10_TECHNICAL_COMPLETION_REPORT.md)
- [Stage 10 final status](./STAGE10_FINAL_STATUS.md)

### Private repository preparation and broader system scope

The proposed private repository is a source-and-documentation repository. It excludes all model
artifacts, original or processed datasets, splits, generated machine-readable evaluation outputs,
Python caches, virtual environments, build output, local audit reports with private paths,
detailed example-level validation notes, and unsent Stage 8B permission/contact drafts. Private
hosting does not resolve data, model, privacy, or third-party
redistribution rights. The `.gitignore` changes only express these exclusions; they have not yet
been verified with Git because this folder has no `.git` directory.

The isolated Message Analysis Agent is the only one of the planned six agents currently represented
as an implemented agent in this project. The other five planned agents are not implemented here;
their names and specifications are not established in the inspected project documentation. The
complete six-agent system must not be described as implemented.

#### Message Analysis Agent summary

The current isolated candidate is a TF-IDF text pipeline with a calibrated Linear SVM
(`CalibratedClassifierCV`, sigmoid calibration); the saved pipeline includes its fitted vectorizer
and preprocessing. The agent accepts SMS or email (optional subject), applies the exact frozen
`0.1456` threshold, and returns a structured classification with separately sourced model terms,
context/phrase indicators, and local structural URL observations. It does not open URLs or replace
the production Logistic Regression API.

For local development, the authorized candidate artifact is expected at
`models/experiments/stage4d_20261129/linear_svm.joblib`. It is not included in this repository.
An authorized local developer may instead pass a trusted artifact path to `LinearSVMCandidate` and
inject that candidate into `LinearSVMCandidateAdapter`/`IsolatedMessageAnalysisAgent`; see the
[agent README](./experimental_integration/message_analysis_agent/README.md) for a Python example.
This is a local constructor parameter, not an API or untrusted-user setting. Never load an
untrusted pickle/joblib artifact.

Run the isolated tests from the project root after provisioning the authorized candidate artifact:

```powershell
python -m pytest -q experimental_integration/linear_svm_candidate/tests experimental_integration/message_analysis_agent/tests
```

Stage 7's 40 hand-prepared synthetic examples (SMS 20 and email 20; each channel 10 legitimate and
10 phishing) yielded SMS accuracy 0.90 and email accuracy 0.65. The email diagnostic had precision
0.60, recall 0.90, F1 0.72, F2 0.8182, 6 false positives and 1 false negative. These small synthetic
figures are not real-world estimates. The Stage 4E benchmark is source-confounded for email, there
is no independent real-world email validation, and the model-selection rationale remains
unresolved; do not use held-out results to supply a rationale after the fact. The Stage 10
scikit-learn 1.9.1 smoke test loaded the candidate but warned that its artifact was serialized under
1.9.0. Clean compatibility is not verified.

The trained production and experimental models, source datasets and processed splits are excluded
pending rights/privacy review. Private GitHub hosting does not grant redistribution rights. The
Stage 8B data sources remain blocked; Avocado is **NOT APPROVED FOR COLLECTION**. No LICENSE file
was found in the inspected project, so this proposed private repository does not grant an
open-source license.
