# Isolated Message Analysis Agent Architecture

## Component Flow

1. `agent.py` validates channel, body, subject and the combined email length.
2. For email analysis, script/style content is masked before inference; the shared project cleaner
   then prepares the same subject/body text for the candidate pipeline.
3. It calls `LinearSVMCandidateAdapter` from Stage 5.
4. The Stage 5 adapter loads the frozen Linear SVM artifact and calls the calibrated pipeline.
5. `evidence.py` collects:
   - Positive- and negative-sign Linear SVM feature terms, separately and deterministically
   - Context indicators and configured suspicious phrases from visible message text
   - URLs and local structural URL warnings, without opening or resolving them
6. `agent.py` validates the returned score, label and threshold, then returns one structured dictionary.

## Production Boundary

The agent is isolated under `experimental_integration/message_analysis_agent`.

The local FastAPI application exposes the agent through the separate
`/api/message-agent/meta` and `/api/message-agent/analyse` routes, and the browser interface uses
those routes. The production `/api/analyse` route and `src/analysis.py` continue to use the
production `PhishingDetector`; the agent does not replace or modify that classifier.

## Classification

The candidate is the only classifier. The candidate rejects non-frozen threshold overrides and
exposes `0.1456` as a read-only value. The agent also checks that the adapter and prediction use
that exact threshold.

No fallback to Logistic Regression or heuristics is used when the candidate fails.

## Evidence Separation

Model evidence is identified as `linear_svm` evidence. Feature terms are ranked by signed
coefficient-weight contribution; positive terms are supporting and negative terms are opposing.
Zero-weight terms are omitted. These are not a decomposition of the calibrated probability.

Heuristic evidence is identified as context, suspicious-phrase or URL evidence.

Weighted terms do not prove malicious intent. URL and phrase findings are warnings, not proof.
The agent does not visit URLs, transmit message content, or execute attachments.

## Known provenance limitation

Stage 5 documents the Linear SVM as the isolated candidate, but the available records do not explain
why it was chosen over the Stage 4D validation F2 leader. The Stage 4E held-out test is explicitly
not a selection source. The response metadata identifies this unresolved rationale instead of
claiming test-driven selection.
