import React, { useState } from "react";
import type { ExecutionHumanCheckpointRecord } from "../../shared/execution-contracts.js";

export function ExecutionCheckpointPanel({
  checkpoints,
  onApprove,
  onReject,
  onRequestRevision,
}: {
  checkpoints: ExecutionHumanCheckpointRecord[];
  onApprove: (checkpointId: string, note?: string) => void;
  onReject: (checkpointId: string, note?: string) => void;
  onRequestRevision: (checkpointId: string, note?: string) => void;
}) {
  const [note, setNote] = useState("");
  const pending = checkpoints.filter((c) => c.status === "pending");
  if (pending.length === 0) return null;

  return (
    <section className="exec-checkpoint-panel" aria-label="Human Checkpoints">
      <h3 className="exec-section-title">Human Checkpoint Required</h3>
      {pending.map((cp) => (
        <div key={cp.checkpoint_id} className="exec-checkpoint-card">
          <p>{cp.prompt_summary}</p>
          <label className="exec-note-label">
            Decision Note
            <input
              type="text"
              className="exec-input"
              value={note}
              onChange={(e) => setNote(e.target.value)}
              placeholder="Optional note"
            />
          </label>
          <div className="exec-checkpoint-actions">
            <button
              type="button"
              className="exec-btn exec-btn-primary"
              onClick={() => onApprove(cp.checkpoint_id, note || undefined)}
            >
              Approve &amp; Continue
            </button>
            <button
              type="button"
              className="exec-btn exec-btn-warn"
              onClick={() => onRequestRevision(cp.checkpoint_id, note || undefined)}
            >
              Request Revision
            </button>
            <button
              type="button"
              className="exec-btn exec-btn-danger"
              onClick={() => onReject(cp.checkpoint_id, note || undefined)}
            >
              Reject
            </button>
          </div>
        </div>
      ))}
    </section>
  );
}
