function EmptyState({ meta }) {
  return (
    <>
      <div className="verdict-head">
        <h2 id="verdict-title" className="panel-title">Message Analysis Agent</h2>
      </div>
      <p className="empty-note">
        No message checked yet. Paste an email or SMS, or choose one of the demonstration examples.
      </p>
      <p className="quiet">
        The isolated Linear SVM uses a frozen {Number(meta?.threshold ?? 0.1456).toFixed(4)} threshold.
        Message content is analysed locally; extracted URLs are not opened.
      </p>
    </>
  );
}

function getAnalysedText(input) {
  if (!input) return "";
  if (input.channel !== "email") return input.message;
  const subject = (input.subject || "").trim();
  const body = input.message.trim();
  return subject && body ? `${subject}\n${body}` : subject || body;
}

function messageSegments(text, evidence) {
  if (!text) return [];
  const codePointOffsets = [0];
  for (const character of text) {
    codePointOffsets.push(codePointOffsets[codePointOffsets.length - 1] + character.length);
  }

  const ranges = [];
  for (const item of evidence.context || []) {
    if (Number.isInteger(item.start) && Number.isInteger(item.end)
      && item.start >= 0 && item.end > item.start && item.end <= codePointOffsets.length - 1) {
      ranges.push([codePointOffsets[item.start], codePointOffsets[item.end]]);
    }
  }
  for (const item of evidence.suspicious_phrases || []) {
    if (!item.matched_text) continue;
    const escaped = item.matched_text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const matcher = new RegExp(escaped, "giu");
    for (const match of text.matchAll(matcher)) {
      ranges.push([match.index, match.index + match[0].length]);
    }
  }

  ranges.sort((left, right) => left[0] - right[0]);
  const merged = [];
  for (const range of ranges) {
    const previous = merged[merged.length - 1];
    if (previous && range[0] <= previous[1]) previous[1] = Math.max(previous[1], range[1]);
    else merged.push([...range]);
  }

  const segments = [];
  let offset = 0;
  for (const [start, end] of merged) {
    if (start > offset) segments.push({ text: text.slice(offset, start), flagged: false });
    segments.push({ text: text.slice(start, end), flagged: true });
    offset = end;
  }
  if (offset < text.length) segments.push({ text: text.slice(offset), flagged: false });
  return segments;
}

function MessageScan({ text, evidence, resultId }) {
  const segments = messageSegments(text, evidence);
  const total = Math.max(1, text.length);
  let offset = 0;
  return (
    <div className="scan" key={resultId}>
      <span className="scan-line" aria-hidden="true" />
      <p className="scan-text">
        {segments.map((segment, index) => {
          const start = offset;
          offset += segment.text.length;
          if (!segment.flagged) return <span key={index}>{segment.text}</span>;
          const delay = Math.round(150 + (start / total) * 750);
          return <mark key={index} style={{ "--delay": `${delay}ms` }}>{segment.text}</mark>;
        })}
      </p>
    </div>
  );
}

function ScoreBar({ score, threshold }) {
  const scorePercent = Math.max(0, Math.min(100, score * 100));
  const thresholdPercent = Math.max(0, Math.min(100, threshold * 100));
  return (
    <div className="agent-score" aria-label="Model score and classification threshold">
      <div className="agent-score-values">
        <strong>Model score: {score.toFixed(4)}</strong>
        <span>Threshold: {threshold.toFixed(4)}</span>
      </div>
      <div
        className="agent-score-track"
        role="meter"
        aria-valuemin="0"
        aria-valuemax="1"
        aria-valuenow={score}
        aria-label="Calibrated model score"
      >
        <span className="agent-score-fill" style={{ width: `${scorePercent}%` }} />
        <span
          className="agent-score-threshold"
          style={{ left: `${thresholdPercent}%` }}
          title={`Classification threshold ${threshold.toFixed(4)}`}
        />
      </div>
      <p className="quiet">Calibrated score, not a guaranteed probability or complete risk score.</p>
    </div>
  );
}

function EvidenceList({ title, items, renderItem }) {
  return (
    <section className="block">
      <h3 className="block-title">{title}</h3>
      {!items.length ? (
        <p className="quiet">No evidence of this type was reported.</p>
      ) : (
        <ul className="phrase-list">
          {items.map((item, index) => (
            <li key={`${title}-${index}`}>{renderItem(item)}</li>
          ))}
        </ul>
      )}
    </section>
  );
}

function MessageEvidence({ evidence }) {
  const model = evidence.model || [];
  const supporting = model.filter((item) => item.category === "supporting_weight");
  const opposing = model.filter((item) => item.category === "opposing_weight");

  return (
    <>
      <EvidenceList
        title="Model evidence supporting phishing"
        items={supporting}
        renderItem={(item) => (
          <>
            <span className="phrase">{item.evidence}</span>
            <span className="phrase-why">{item.description}</span>
          </>
        )}
      />
      <EvidenceList
        title="Model evidence opposing phishing"
        items={opposing}
        renderItem={(item) => (
          <>
            <span className="phrase">{item.evidence}</span>
            <span className="phrase-why">{item.description}</span>
          </>
        )}
      />
      <EvidenceList
        title="Context indicators"
        items={evidence.context || []}
        renderItem={(item) => (
          <>
            <span className="phrase">{item.matched_text}</span>
            <span className="phrase-why">{item.description}</span>
          </>
        )}
      />
      <EvidenceList
        title="Suspicious phrase matches"
        items={evidence.suspicious_phrases || []}
        renderItem={(item) => (
          <>
            <span className="phrase">“{item.matched_text}”</span>
            <span className="phrase-why">{item.description}</span>
          </>
        )}
      />
      <EvidenceList
        title="URL structure indicators"
        items={evidence.url || []}
        renderItem={(item) => (
          <>
            <span className="phrase">{item.url}</span>
            <span className="phrase-why">{item.description}: {item.evidence}</span>
          </>
        )}
      />
      <section className="block">
        <h3 className="block-title">Extracted URLs</h3>
        {!(evidence.extracted_urls || []).length ? (
          <p className="quiet">No URL detected.</p>
        ) : (
          <>
            <ul className="link-list">
              {evidence.extracted_urls.map((item, index) => (
                <li key={`${item.url}-${index}`}>
                  <div className="link-head">
                    <span className="link-url">{item.url}</span>
                    <span className="link-host">{item.scheme || "no scheme"}</span>
                  </div>
                  {item.security_notes?.length > 0 && (
                    <ul className="warnings">
                      {item.security_notes.map((note) => <li key={note}>{note}</li>)}
                    </ul>
                  )}
                </li>
              ))}
            </ul>
            <p className="quiet">URLs are shown for inspection only; they were not opened or resolved.</p>
          </>
        )}
      </section>
    </>
  );
}

function AgentResult({ result, text, resultId }) {
  const phishing = result.classification === "phishing";
  const classificationLabel = phishing ? "Potential phishing" : "Not classified as phishing";
  const className = phishing ? "high" : "low";

  return (
    <div className="verdict">
      <div className="verdict-head">
        <h2 id="verdict-title" className="panel-title">Message Analysis Agent</h2>
      </div>
      <div className="verdict-top agent-verdict-top">
        <div className="verdict-words">
          <p className={`verdict-title risk-${className}`}>{classificationLabel}</p>
          <span className={`pill pill-${className}`}>{result.classification}</span>
          <p className="verdict-caption">Isolated Linear SVM classification</p>
        </div>
        <ScoreBar score={result.phishing_score} threshold={result.threshold} />
      </div>
      <p className="finding">{result.explanation}</p>

      {result.warnings.length > 0 && (
        <section className="block">
          <h3 className="block-title">Warnings</h3>
          <ul className="agent-warning-list">
            {result.warnings.map((warning, index) => <li key={`${index}-${warning}`}>{warning}</li>)}
          </ul>
        </section>
      )}

      {text && (
        <section className="block">
          <h3 className="block-title">Message analysis</h3>
          <MessageScan text={text} evidence={result.evidence} resultId={resultId} />
          <p className="quiet">Highlights show matched context indicators and suspicious phrases.</p>
        </section>
      )}
      <MessageEvidence evidence={result.evidence} />

      <p className="quiet">
        Model terms and heuristic indicators explain analysis signals; they do not prove malicious intent.
        HTTPS does not establish trustworthiness, and HTTP alone does not establish phishing.
      </p>
    </div>
  );
}

export default function ResultPanel({
  panelRef, meta, metaError, result, analysedInput, resultId, pending, error,
}) {
  const problem = metaError || error;
  return (
    <section ref={panelRef} className={`panel result rise ${pending ? "is-pending" : ""}`} style={{ "--i": 2 }}
      aria-labelledby="verdict-title" aria-busy={pending}>
      <span className="progress" aria-hidden="true" />

      {problem && (
        <div className="problem" role="alert">
          <h2 id="verdict-title" className="panel-title">Message Analysis Agent</h2>
          <p className="problem-message">{problem.message}</p>
          {problem.instructions && <pre className="problem-code">{problem.instructions}</pre>}
        </div>
      )}

      {!problem && !result && <EmptyState meta={meta} />}
      {!problem && result && (
        <AgentResult
          result={result}
          text={getAnalysedText(analysedInput)}
          resultId={resultId}
        />
      )}
    </section>
  );
}
