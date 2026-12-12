import React, { useCallback, useEffect, useState } from "react";
import type {
  ChangeOperationRecord,
  ChangeProposalRecord,
} from "../../shared/workspace-change-contracts.js";
import type { WorkspaceRootRecord } from "../../shared/workspace-root-contracts.js";
import type { WorkspaceQuarantineItemRecord } from "../../shared/workspace-tool-contracts.js";

export function WorkspaceAccessPanel({ projectId = "default-project" }: { projectId?: string }) {
  const [roots, setRoots] = useState<WorkspaceRootRecord[]>([]);
  const [proposals, setProposals] = useState<ChangeProposalRecord[]>([]);
  const [operations, setOperations] = useState<ChangeOperationRecord[]>([]);
  const [quarantine, setQuarantine] = useState<WorkspaceQuarantineItemRecord[]>([]);
  const [selectedProposal, setSelectedProposal] = useState<ChangeProposalRecord | null>(null);
  const [error, setError] = useState<string | null>(null);

  const bridge = window.sovereign?.workspaceTools;

  const refresh = useCallback(async () => {
    if (!bridge) return;
    const [rRes, pRes, oRes, qRes] = await Promise.all([
      bridge.listRoots({ project_id: projectId }),
      bridge.listProposals(),
      bridge.listOperations(),
      bridge.listQuarantine(),
    ]);
    if (rRes.ok && rRes.data) setRoots(rRes.data.workspace_roots);
    if (pRes.ok && pRes.data) setProposals(pRes.data.proposals);
    if (oRes.ok && oRes.data) setOperations(oRes.data.operations);
    if (qRes.ok && qRes.data) setQuarantine(qRes.data.quarantine_items);
  }, [bridge, projectId]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const handleSelectFolder = async () => {
    if (!bridge) return;
    setError(null);
    const sel = await bridge.selectRoot();
    if (!sel.ok || !sel.data) {
      if (!sel.cancelled) setError(sel.error ?? "Folder selection failed.");
      return;
    }
    const reg = await bridge.registerRoot({
      project_id: projectId,
      selection_token: sel.data.selection_token,
    });
    if (!reg.ok) {
      setError(reg.error ?? "Failed to register workspace root.");
      return;
    }
    await refresh();
  };

  const handleInspectProposal = async (proposalId: string) => {
    if (!bridge) return;
    const res = await bridge.getProposal(proposalId);
    if (res.ok && res.data) setSelectedProposal(res.data.proposal);
  };

  const handleApproveProposal = async (p: ChangeProposalRecord) => {
    if (!bridge) return;
    const res = await bridge.approveProposal(p.change_proposal_id, p.revision);
    if (!res.ok) {
      setError(res.error ?? "Failed to approve proposal.");
      return;
    }
    setSelectedProposal(res.data?.proposal ?? null);
    await refresh();
  };

  const handleRejectProposal = async (p: ChangeProposalRecord) => {
    if (!bridge) return;
    const res = await bridge.rejectProposal(p.change_proposal_id, p.revision);
    if (!res.ok) {
      setError(res.error ?? "Failed to reject proposal.");
      return;
    }
    setSelectedProposal(res.data?.proposal ?? null);
    await refresh();
  };

  return (
    <section className="ws-tools-panel" aria-label="Workspace Access and Changes">
      <header className="ws-panel-header">
        <h3>Workspace Access</h3>
        <button type="button" className="tool-btn tool-btn-primary" onClick={() => void handleSelectFolder()}>
          Select Folder
        </button>
      </header>
      {error && (
        <div className="tool-error" role="alert">
          {error}
        </div>
      )}

      {roots.length === 0 ? (
        <p className="tool-muted">No workspace folders bound.</p>
      ) : (
        <ul className="tool-list">
          {roots.map((r) => (
            <li key={r.workspace_root_id} className="tool-item">
              <span>
                <strong>{r.safe_name}</strong> ({r.availability_state}) · Policy v{r.policy_version}
              </span>
              <div className="tool-actions">
                <button
                  type="button"
                  className="tool-btn"
                  onClick={() => void bridge?.validateRoot(r.workspace_root_id).then(refresh)}
                >
                  Revalidate
                </button>
                <button
                  type="button"
                  className="tool-btn tool-btn-warn"
                  onClick={() => void bridge?.revokeRoot(r.workspace_root_id, r.revision).then(refresh)}
                >
                  Revoke Access
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}

      <h3>Proposed Changes</h3>
      {proposals.length === 0 ? (
        <p className="tool-muted">No pending change proposals.</p>
      ) : (
        <ul className="tool-list">
          {proposals.map((p) => (
            <li key={p.change_proposal_id}>
              <button
                type="button"
                className="tool-item"
                onClick={() => void handleInspectProposal(p.change_proposal_id)}
              >
                <span>{p.safe_summary}</span>
                <span className="tool-muted">
                  {p.operation_kind} · {p.state} · Risk: {p.risk_level}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}

      {selectedProposal && (
        <section className="ws-diff-review" aria-label="Diff Review">
          <h4>Diff Review: {selectedProposal.safe_summary}</h4>
          {selectedProposal.items.map((item) => (
            <div key={item.item_id}>
              <p>
                <code>{item.relative_path}</code> ({item.changed_line_count} changed lines)
              </p>
              {item.unified_diff && (
                <pre className="tool-manifest-pre" tabIndex={0}>
                  {item.unified_diff}
                </pre>
              )}
            </div>
          ))}
          {selectedProposal.state === "awaiting-approval" && (
            <div className="tool-actions">
              <button
                type="button"
                className="tool-btn tool-btn-primary"
                onClick={() => void handleApproveProposal(selectedProposal)}
              >
                Approve
              </button>
              <button
                type="button"
                className="tool-btn tool-btn-warn"
                onClick={() => void handleRejectProposal(selectedProposal)}
              >
                Reject
              </button>
            </div>
          )}
        </section>
      )}

      <h3>Applied Changes</h3>
      {operations.length === 0 ? (
        <p className="tool-muted">No applied workspace changes.</p>
      ) : (
        <ul className="tool-list">
          {operations.map((op) => (
            <li key={op.change_operation_id} className="tool-item">
              <span>
                {op.operation_kind}: <code>{op.relative_path}</code> ({op.state})
              </span>
              <span className="tool-muted">
                Snapshot: {op.snapshot_id ? "Available" : "None"}
              </span>
            </li>
          ))}
        </ul>
      )}

      <h3>Quarantine</h3>
      {quarantine.length === 0 ? (
        <p className="tool-muted">No quarantined items.</p>
      ) : (
        <ul className="tool-list">
          {quarantine.map((q) => (
            <li key={q.quarantine_id} className="tool-item">
              <span>
                <code>{q.original_relative_path}</code> ({q.item_kind}) — {q.state}
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
