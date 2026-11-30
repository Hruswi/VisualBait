# VisualBait Stage 10 — Independent Dataset and Permission Report

## Finding

**Independent real-world email evaluation is not available. No candidate source is approved for
collection.** The Stage 8B planning, source discovery, contact verification and LDC inquiry
preparation remain planning only. No emails or forms were sent; no dataset or sample was downloaded
or copied. Avocado Research Email Collection (LDC2015T03) remains **NOT APPROVED FOR COLLECTION**.

## Existing evaluation evidence

- Stage 4D/4E use the existing project data and splits. The Stage 4E report records 1,626 test
  records (1,336 legitimate; 290 phishing), including source-confounded email subsets. This is not
  a new independent dataset.
- Stage 7 uses 40 synthetic, manually prepared examples (SMS 20; email 20; each channel has 10
  legitimate and 10 phishing). Email accuracy was 0.65, with 6 false positives and 1 false
  negative. This is a small diagnostic set, not real-world accuracy.
- Stage 7.5 and 7.6 investigate those synthetic outcomes and warning behavior; they do not add
  independent labeled email records.
- Stage 8B reports document candidate sources and blockers. No source passed the documented
  source-specific rights, privacy, provenance, label, overlap and retention gate.

## Candidate-source status

| Candidate | Stage 8B contact state | Stage 10 collection status | Key outstanding blocker |
|---|---|---|---|
| Nigerian Fraud / CLAIR | No verified current dataset-owner route | **NOT APPROVED FOR COLLECTION** | Authoritative custodian, underlying-content rights, label definitions, privacy and overlap. |
| Avocado Research Email Collection / LDC2015T03 | Official catalog licensing route; no direct email verified | **NOT APPROVED FOR COLLECTION** | Applicable agreements and written coverage for offline evaluation, local storage, redaction, duplicate checks, metrics, excerpts, labels, retention and underlying email content. |
| CMU Enron | Official maintainer route partially verified; authority over underlying messages not established | **NOT APPROVED FOR COLLECTION** | Rights, privacy, retention, record authenticity, label review and overlap. |
| TREC 2005 | Named copyright-holder route verified | **NOT APPROVED FOR COLLECTION** | Published terms restrict use to registered TREC 2005 participants and prohibit publishing corpus material; written exception and permitted use unresolved. |
| Separate Kaggle Phishing Email Detection dataset | Uploader discussion route verified, not rights authority | **NOT APPROVED FOR COLLECTION** | Component provenance, underlying message rights, label semantics, PII and overlap. |
| CEAS-08 / Ling-Spam | Researcher/contact routes partially verified, custodian authority unresolved | **NOT APPROVED FOR COLLECTION** | Current source custodian, terms, generic-spam-vs-phishing labels, privacy and overlap. |
| Kaggle Phish No More combined corpus | Excluded as an independent source without component-level clearance | **NOT SUITABLE AS A SINGLE INDEPENDENT SOURCE** | Components include known existing-source overlap; provenance, rights and label lineage not cleared. |
| Nazario / SpamAssassin / existing processed data and splits | Known VisualBait sources or derivative data | **NOT INDEPENDENT** | Existing training/validation/test source overlap; SpamAssassin generic spam is not equivalent to phishing. |

## Permission and provenance gate

Before any source-specific collection approval, require authoritative source identity, applicable
license or written permission covering the exact purpose, privacy and redaction rules, label
semantics, duplicate/overlap permissions and method, retention/deletion conditions, and explicit
user approval. Keep original labels distinct from researcher-adjudicated phishing/legitimate
labels; do not convert generic spam to phishing without evidence. For Avocado, the prepared LDC
draft is inquiry-only and does not imply consent.

After any future approved collection, record source/version, record identifiers, provenance and
collection date, original label definitions, redaction review, duplicate groups, review/adjudication,
source overlap and retention evidence. Exclude ambiguous/unlicensed records. Do not reproduce
message text, subjects, headers or excerpts unless expressly authorized.

## Recommendation

Continue documentation and permission planning only. Contact, collection, dataset construction,
redaction of acquired messages, label adjudication, evaluation, threshold/model work or publication
of message content each requires the relevant permission and explicit approval. Do not claim
research-grade generalization or academic email accuracy until a genuinely independent, permitted,
privacy-reviewed evaluation has been completed.

## Protection

No email records were downloaded, copied, opened, or evaluated for this report. Existing datasets,
models, threshold, agent, API and frontend were not modified.
