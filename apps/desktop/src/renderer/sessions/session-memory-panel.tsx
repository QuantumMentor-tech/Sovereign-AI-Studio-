import React, { useCallback, useEffect, useState } from "react";
import type { SessionMemoryConflictRecord } from "../../shared/memory-conflict-contracts.js";
import type { SessionContextPreview } from "../../shared/session-context-contracts.js";
import type {
  SessionMemoryCandidateRecord,
  SessionMemoryItemRecord,
  SessionMemorySettings,
} from "../../shared/session-memory-contracts.js";
import type { SessionSummaryRecord } from "../../shared/session-summary-contracts.js";

export function SessionMemoryPanel({ sessionId }: { sessionId: string }) {
  const [settings, setSettings] = useState<SessionMemorySettings | null>(null);
  const [items, setItems] = useState<SessionMemoryItemRecord[]>([]);
  const [candidates, setCandidates] = useState<SessionMemoryCandidateRecord[]>([]);
  const [summaries, setSummaries] = useState<SessionSummaryRecord[]>([]);
  const [conflicts, setConflicts] = useState<SessionMemoryConflictRecord[]>([]);
  const [contextPreview, setContextPreview] = useState<SessionContextPreview | null>(null);
  const [error, setError] = useState<string | null>(null);

  const bridge = window.sovereign?.sessionMemory;

  const refresh = useCallback(async () => {
    if (!bridge || !sessionId) return;
    const [sRes, iRes, cRes, sumRes, confRes, ctxRes] = await Promise.all([
      bridge.getSettings(sessionId),
      bridge.listItems(sessionId),
      bridge.listCandidates(sessionId),
      bridge.listSummaries(sessionId),
      bridge.listConflicts(sessionId),
      bridge.previewContext(sessionId),
    ]);
    if (sRes.ok && sRes.data) setSettings(sRes.data.settings);
    if (iRes.ok && iRes.data) setItems(iRes.data.items);
    if (cRes.ok && cRes.data) setCandidates(cRes.data.candidates);
    if (sumRes.ok && sumRes.data) setSummaries(sumRes.data.summaries);
    if (confRes.ok && confRes.data) setConflicts(confRes.data.conflicts);
    if (ctxRes.ok && ctxRes.data) setContextPreview(ctxRes.data);
  }, [bridge, sessionId]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const handleApproveCandidate = async (cand: SessionMemoryCandidateRecord) => {
    if (!bridge) return;
    const res = await bridge.approveCandidate(sessionId, cand.candidate_id, {
      expected_revision: cand.revision,
    });
    if (res.ok) await refresh();
    else setError(res.error ?? "Failed to approve candidate.");
  };

  const handleDeleteItem = async (item: SessionMemoryItemRecord) => {
    if (!bridge) return;
    const res = await bridge.deleteItem(sessionId, item.memory_item_id, {
      expected_revision: item.revision,
    });
    if (res.ok) await refresh();
    else setError(res.error ?? "Failed to delete memory item.");
  };

  return (
    <section className="session-memory-panel" aria-label="Session Memory and Context">
      <header className="memory-header">
        <h3>Conversation Memory (Current Session Only)</h3>
        {settings && (
          <p className="tool-muted" role="note">
            Mode: {settings.memory_mode} ·{" "}
            {settings.memory_mode !== "structured-session-memory"
              ? "Structured session memory is off until you enable it."
              : "Structured session memory enabled."}
          </p>
        )}
      </header>
      {error && (
        <div className="tool-error" role="alert">
          {error}
        </div>
      )}

      <h4>Pending Candidates ({candidates.filter((c) => c.status === "candidate").length})</h4>
      <ul className="tool-list">
        {candidates
          .filter((c) => c.status === "candidate")
          .map((c) => (
            <li key={c.candidate_id} className="tool-item">
              <span>
                <strong>[{c.memory_type}] {c.title}</strong> — {c.safe_summary} ({c.verification_state}, {c.confidence})
              </span>
              <button type="button" onClick={() => void handleApproveCandidate(c)}>
                Approve
              </button>
            </li>
          ))}
      </ul>

      <h4>Approved Session Memory ({items.filter((i) => i.status === "approved").length})</h4>
      <ul className="tool-list">
        {items
          .filter((i) => i.status === "approved")
          .map((i) => (
            <li key={i.memory_item_id} className="tool-item">
              <span>
                <strong>[{i.memory_type}] {i.title}</strong> — {i.safe_summary} ({i.verification_state})
              </span>
              <button type="button" onClick={() => void handleDeleteItem(i)}>
                Delete
              </button>
            </li>
          ))}
      </ul>

      <h4>Summaries ({summaries.length})</h4>
      <ul className="tool-list">
        {summaries.map((sm) => (
          <li key={sm.summary_id} className="tool-item">
            <span>
              <strong>Rev {sm.summary_revision}</strong> (messages {sm.covered_message_start}..
              {sm.covered_message_end}) {sm.superseded ? "[Superseded]" : "[Active]"}: {sm.summary_text}
            </span>
          </li>
        ))}
      </ul>

      <h4>Conflicts ({conflicts.length})</h4>
      <ul className="tool-list">
        {conflicts.map((cf) => (
          <li key={cf.conflict_id} className="tool-item">
            <span>
              <strong>{cf.conflict_type}</strong> ({cf.resolution_state}): {cf.safe_summary}
            </span>
          </li>
        ))}
      </ul>

      {contextPreview && (
        <div className="context-inspector" role="region" aria-label="Context Inspector">
          <h4>Context Inspector</h4>
          <p>
            Total Estimated Tokens: {contextPreview.total_estimated_tokens} · Memory:{" "}
            {contextPreview.memory_tokens}/{contextPreview.memory_budget_tokens} · Summary:{" "}
            {contextPreview.summary_tokens}
          </p>
        </div>
      )}
    </section>
  );
}
