import React, { useCallback, useEffect, useState } from "react";
import type {
  BrowserSessionRecord,
  UrlInspectionResult,
} from "../../shared/browser-contracts.js";
import type { ResearchCitationRecord } from "../../shared/citation-contracts.js";
import type {
  ResearchEvidenceRecord,
  SourceComparisonRecord,
} from "../../shared/evidence-contracts.js";
import type {
  ResearchSourceRecord,
  SourceSetRecord,
} from "../../shared/research-source-contracts.js";

export function BrowserResearchPanel() {
  const [urlInput, setUrlInput] = useState("");
  const [inspection, setInspection] = useState<UrlInspectionResult | null>(null);
  const [sessions, setSessions] = useState<BrowserSessionRecord[]>([]);
  const [sourceSets, setSourceSets] = useState<SourceSetRecord[]>([]);
  const [selectedSet, setSelectedSet] = useState<SourceSetRecord | null>(null);
  const [sources, setSources] = useState<ResearchSourceRecord[]>([]);
  const [selectedSource, setSelectedSource] = useState<ResearchSourceRecord | null>(null);
  const [evidence, setEvidence] = useState<ResearchEvidenceRecord[]>([]);
  const [citations, setCitations] = useState<ResearchCitationRecord[]>([]);
  const [comparison, setComparison] = useState<SourceComparisonRecord | null>(null);
  const [error, setError] = useState<string | null>(null);

  const browserBridge = window.sovereign?.browser;
  const researchBridge = window.sovereign?.research;

  const refresh = useCallback(async () => {
    if (!browserBridge || !researchBridge) return;
    const [sessRes, setsRes] = await Promise.all([
      browserBridge.listSessions(),
      researchBridge.listSourceSets(),
    ]);
    if (sessRes.ok && sessRes.data) setSessions(sessRes.data.sessions);
    if (setsRes.ok && setsRes.data) setSourceSets(setsRes.data.source_sets);
  }, [browserBridge, researchBridge]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const handleInspectUrl = async () => {
    if (!browserBridge) return;
    setError(null);
    const res = await browserBridge.inspectUrl(urlInput);
    if (res.ok && res.data) {
      setInspection(res.data);
    } else {
      setError(res.error ?? "URL inspection failed.");
    }
  };

  const handleCancelSession = async (sessionId: string) => {
    if (!browserBridge) return;
    const res = await browserBridge.cancelSession(sessionId);
    if (res.ok) {
      await refresh();
    } else {
      setError(res.error ?? "Failed to cancel session.");
    }
  };

  const handleSelectSet = async (setItem: SourceSetRecord) => {
    setSelectedSet(setItem);
    setSelectedSource(null);
    setEvidence([]);
    if (!researchBridge) return;
    const [srcRes, citRes, cmpRes] = await Promise.all([
      researchBridge.listSources(setItem.source_set_id),
      researchBridge.listCitations(setItem.source_set_id),
      researchBridge.getComparison(setItem.source_set_id),
    ]);
    if (srcRes.ok && srcRes.data) setSources(srcRes.data.sources);
    if (citRes.ok && citRes.data) setCitations(citRes.data.citations);
    if (cmpRes.ok && cmpRes.data) setComparison(cmpRes.data.comparison);
  };

  const handleSelectSource = async (src: ResearchSourceRecord) => {
    setSelectedSource(src);
    if (!researchBridge) return;
    const evRes = await researchBridge.listEvidence(src.source_id);
    if (evRes.ok && evRes.data) setEvidence(evRes.data.evidence);
  };

  return (
    <section className="browser-research-panel" aria-label="Browser and Research Workspace">
      <header className="research-header">
        <h3>Public Research &amp; Network Security (HTTPS-Only Default)</h3>
      </header>
      {error && (
        <div className="tool-error" role="alert">
          {error}
        </div>
      )}

      <div className="url-review-box">
        <label htmlFor="research-url-input">Inspect Public URL</label>
        <input
          id="research-url-input"
          type="text"
          value={urlInput}
          onChange={(e) => setUrlInput(e.target.value)}
          placeholder="https://example.com/article"
        />
        <button type="button" onClick={() => void handleInspectUrl()}>
          Inspect URL
        </button>

        {inspection && (
          <div className="url-inspection-result" role="region" aria-label="URL Review">
            {inspection.valid ? (
              <div>
                <p>
                  <strong>Normalized URL:</strong> <code>{inspection.normalized_url}</code>
                </p>
                <p>
                  <strong>Host:</strong> {inspection.hostname} · <strong>Scheme:</strong> {inspection.scheme} ·{" "}
                  <strong>Port:</strong> {inspection.port}
                </p>
                <p>
                  <strong>Policy:</strong> {inspection.cookie_policy} · Downloads: {inspection.download_policy} ·{" "}
                  Max Redirects: {inspection.max_redirects}
                </p>
                {inspection.http_warning && (
                  <p role="alert">Warning: Plaintext HTTP transport requires explicit approval.</p>
                )}
              </div>
            ) : (
              <p role="alert">Blocked: {inspection.blocked_reason}</p>
            )}
          </div>
        )}
      </div>

      <h4>Approved Browser Sessions ({sessions.length})</h4>
      <ul className="tool-list">
        {sessions.map((s) => (
          <li key={s.browser_session_id} className="tool-item">
            <span>
              <strong>{s.browser_session_id}</strong> ({s.mode}) — {s.state} [{s.request_count}/{s.max_pages} pages]
            </span>
            {(s.state === "active" || s.state === "created" || s.state === "validating") && (
              <button type="button" onClick={() => void handleCancelSession(s.browser_session_id)}>
                Cancel Session
              </button>
            )}
          </li>
        ))}
      </ul>

      <h4>Research Source Sets ({sourceSets.length})</h4>
      <ul className="tool-list">
        {sourceSets.map((ss) => (
          <li key={ss.source_set_id}>
            <button type="button" className="tool-item" onClick={() => void handleSelectSet(ss)}>
              <strong>{ss.title}</strong> ({ss.status}) — {ss.source_count} sources
            </button>
          </li>
        ))}
      </ul>

      {selectedSet && (
        <div className="source-set-detail">
          <h4>Sources in {selectedSet.title} ({sources.length})</h4>
          <ul className="tool-list">
            {sources.map((src) => (
              <li key={src.source_id}>
                <button type="button" className="tool-item" onClick={() => void handleSelectSource(src)}>
                  <span>
                    <strong>{src.title || src.hostname}</strong> ({src.freshness_state})
                  </span>
                  <span className="tool-muted">
                    {src.display_url} · Confidence: {src.extraction_confidence} · Robots: {src.robots_state}
                  </span>
                </button>
              </li>
            ))}
          </ul>

          {selectedSource && (
            <div className="evidence-view">
              <h5>Evidence Excerpts ({evidence.length})</h5>
              <table>
                <thead>
                  <tr>
                    <th>Claim</th>
                    <th>Support Type</th>
                    <th>Excerpt</th>
                    <th>Confidence</th>
                  </tr>
                </thead>
                <tbody>
                  {evidence.map((ev) => (
                    <tr key={ev.evidence_id}>
                      <td>{ev.claim_id}</td>
                      <td>{ev.support_type}</td>
                      <td>{ev.excerpt}</td>
                      <td>{ev.confidence}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <h5>Citations ({citations.length})</h5>
          <ul className="tool-list">
            {citations.map((c) => (
              <li key={c.citation_id} className="tool-item">
                <span>[{c.citation_style}] {c.formatted_text}</span>
              </li>
            ))}
          </ul>

          {comparison && (
            <div className="comparison-view">
              <h5>Source Comparison: {comparison.topic}</h5>
              <p>Confidence: {comparison.confidence}</p>
              <p>Agreements: {comparison.agreements.length} · Disagreements: {comparison.disagreements.length}</p>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
