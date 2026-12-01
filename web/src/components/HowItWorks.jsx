import { useState } from "react";

const STEPS = [
  ["Local message processing", "The email or SMS is handled by this local FastAPI application. Message text is not sent to an external analysis service."],
  ["Text preprocessing", "HTML script and style content is masked, then the agent applies its existing text-cleaning pipeline to the visible message and optional email subject."],
  ["Linear SVM classification", "The isolated, calibrated Linear SVM returns a score from 0 to 1. A score at or above the frozen threshold is classified as phishing. The score is not a guaranteed probability."],
  ["Separate evidence", "The result separates weighted model terms from context, suspicious-phrase and URL-structure indicators. Evidence can help explain signals but does not prove malicious intent."],
  ["URL analysis", "URLs are inspected locally for structural warning signs. They are never opened, resolved, or checked with an external service. HTTPS does not prove trustworthiness; HTTP alone does not prove phishing."],
  ["Limitations", "This isolated candidate has no independent real-world email validation, and the documented model-selection rationale remains unresolved. Do not treat the output as proof that a message is safe or malicious."],
];

export default function HowItWorks({ meta }) {
  const [open, setOpen] = useState(false);
  return (
    <section className={`panel how rise ${open ? "is-open" : ""}`} style={{ "--i": 3 }}>
      <h2 className="how-heading">
        <button type="button" className="how-toggle" aria-expanded={open} aria-controls="how-body"
          onClick={() => setOpen((o) => !o)}>
          <span>How it works</span>
          <svg className="chevron" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor"
            strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M4 6l4 4 4-4" /></svg>
        </button>
      </h2>
      <div id="how-body" className={`fold how-fold ${open ? "is-open" : ""}`} inert={!open}>
        <div className="fold-inner">
          <div className="how-grid">
            <ol className="how-steps">
              {STEPS.map(([title, text]) => (
                <li key={title}><strong>{title}.</strong> {text}</li>
              ))}
            </ol>
            <div className="how-side">
              {meta && (
                <div className="how-card">
                  <h3 className="block-title">Frozen classification threshold</h3>
                  <p>
                    The Message Analysis Agent classifies scores ≥{" "}
                    <strong>{Number(meta.threshold).toFixed(4)}</strong> as phishing.
                    This threshold is fixed and is not changed by this application.
                  </p>
                  <p className="quiet">
                    The model artifact was serialized with scikit-learn 1.9.0. This environment uses
                    scikit-learn 1.9.1, so a compatibility warning may appear when it loads.
                  </p>
                </div>
              )}
              <div className="how-card">
                <h3 className="block-title">Main limitations</h3>
                <ul className="limits">
                  <li>Independent real-world email validation has not been completed.</li>
                  <li>The model-selection rationale remains unresolved; benchmark metrics are not a guarantee of real-world performance.</li>
                  <li>Legitimate messages may be flagged and phishing messages may be missed.</li>
                  <li>Sender identity, email headers and attachments are not analysed. URLs are not opened or resolved.</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
