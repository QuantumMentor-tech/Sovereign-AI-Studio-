import React, { useCallback, useEffect, useState } from "react";
import type {
  GitBranchRecord,
  GitCommitRecord,
  GitStatusEntry,
} from "../../shared/git-contracts.js";
import type { GitProposalRecord } from "../../shared/git-proposal-contracts.js";
import type { GitRepositoryRecord } from "../../shared/git-repository-contracts.js";

export function GitToolsPanel() {
  const [repos, setRepos] = useState<GitRepositoryRecord[]>([]);
  const [selectedRepo, setSelectedRepo] = useState<GitRepositoryRecord | null>(null);
  const [changes, setChanges] = useState<GitStatusEntry[]>([]);
  const [branches, setBranches] = useState<GitBranchRecord[]>([]);
  const [history, setHistory] = useState<GitCommitRecord[]>([]);
  const [proposals, setProposals] = useState<GitProposalRecord[]>([]);
  const [error, setError] = useState<string | null>(null);

  const bridge = window.sovereign?.git;

  const refresh = useCallback(async () => {
    if (!bridge) return;
    const [rRes, pRes] = await Promise.all([
      bridge.listRepositories(),
      bridge.listProposals(),
    ]);
    if (rRes.ok && rRes.data) setRepos(rRes.data.repositories);
    if (pRes.ok && pRes.data) setProposals(pRes.data.proposals);
  }, [bridge]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const handleSelectRepo = async (repo: GitRepositoryRecord) => {
    setSelectedRepo(repo);
    if (!bridge) return;
    const [stRes, brRes, hRes] = await Promise.all([
      bridge.getStatus(repo.repository_id),
      bridge.listBranches(repo.repository_id),
      bridge.listHistory(repo.repository_id, { limit: 25 }),
    ]);
    if (stRes.ok && stRes.data) setChanges(stRes.data.entries);
    if (brRes.ok && brRes.data) setBranches(brRes.data.branches);
    if (hRes.ok && hRes.data) setHistory(hRes.data.commits);
  };

  return (
    <section className="git-tools-panel" aria-label="Local Git Source Control">
      <header className="git-header">
        <h3>Local Repositories (Remote Operations Disabled)</h3>
      </header>
      {error && (
        <div className="tool-error" role="alert">
          {error}
        </div>
      )}

      {repos.length === 0 ? (
        <p className="tool-muted">No local Git repositories registered.</p>
      ) : (
        <ul className="tool-list">
          {repos.map((r) => (
            <li key={r.repository_id}>
              <button
                type="button"
                className="tool-item"
                onClick={() => void handleSelectRepo(r)}
              >
                <span>
                  <strong>{r.safe_name}</strong> ({r.repository_state})
                </span>
                <span className="tool-muted">
                  Branch: {r.current_branch ?? "-"} · HEAD: {r.head_commit?.slice(0, 8) ?? "-"}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}

      {selectedRepo && (
        <div className="git-detail">
          <h4>Changes ({changes.length})</h4>
          <ul className="tool-list">
            {changes.map((c) => (
              <li key={c.relative_path} className="tool-item">
                <span>
                  <code>{c.relative_path}</code> [{c.index_state}
                  {c.worktree_state}]
                  {c.protected ? " (Protected — content hidden)" : ""}
                </span>
              </li>
            ))}
          </ul>

          <h4>Local Branches ({branches.length})</h4>
          <ul className="tool-list">
            {branches.map((b) => (
              <li key={b.name} className="tool-item">
                <span>
                  {b.is_current ? "* " : ""}
                  {b.name} ({b.short_commit})
                </span>
              </li>
            ))}
          </ul>

          <h4>Commit History ({history.length})</h4>
          <ul className="tool-list">
            {history.map((cm) => (
              <li key={cm.commit_id} className="tool-item">
                <span>
                  <code>{cm.short_commit_id}</code> {cm.subject}
                </span>
                <span className="tool-muted">
                  {cm.author_display_name} ({cm.author_email_redacted}) · {cm.authored_at}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <h3>Git Proposals</h3>
      {proposals.length === 0 ? (
        <p className="tool-muted">No Git proposals pending.</p>
      ) : (
        <ul className="tool-list">
          {proposals.map((p) => (
            <li key={p.proposal_id} className="tool-item">
              <span>
                {p.safe_summary} ({p.state})
              </span>
              {p.state === "awaiting-approval" && (
                <div className="tool-actions">
                  <button
                    type="button"
                    className="tool-btn tool-btn-primary"
                    onClick={() =>
                      void bridge?.approveProposal(p.proposal_id, p.revision).then((r) => {
                        if (!r.ok) setError(r.error ?? "Approve failed.");
                        return refresh();
                      })
                    }
                  >
                    Approve
                  </button>
                  <button
                    type="button"
                    className="tool-btn tool-btn-warn"
                    onClick={() =>
                      void bridge?.rejectProposal(p.proposal_id, p.revision).then(refresh)
                    }
                  >
                    Reject
                  </button>
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
