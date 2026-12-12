import React, { useCallback, useEffect, useState } from "react";
import type { CommandProfileRecord } from "../../shared/command-profile-contracts.js";
import type { SandboxBackendRecord } from "../../shared/sandbox-contracts.js";
import type {
  CommandProposalRecord,
  SandboxDetectedChange,
  TerminalExecutionRecord,
} from "../../shared/terminal-contracts.js";

export function TerminalToolsPanel() {
  const [backends, setBackends] = useState<SandboxBackendRecord[]>([]);
  const [profiles, setProfiles] = useState<CommandProfileRecord[]>([]);
  const [proposals, setProposals] = useState<CommandProposalRecord[]>([]);
  const [executions, setExecutions] = useState<TerminalExecutionRecord[]>([]);
  const [selectedExec, setSelectedExec] = useState<TerminalExecutionRecord | null>(null);
  const [changes, setChanges] = useState<SandboxDetectedChange[]>([]);
  const [error, setError] = useState<string | null>(null);

  const bridge = window.sovereign?.terminal;

  const refresh = useCallback(async () => {
    if (!bridge) return;
    const [bRes, pRes, prRes, eRes] = await Promise.all([
      bridge.listSandboxBackends(),
      bridge.listCommandProfiles(),
      bridge.listProposals(),
      bridge.listExecutions(),
    ]);
    if (bRes.ok && bRes.data) setBackends(bRes.data.backends);
    if (pRes.ok && pRes.data) setProfiles(pRes.data.profiles);
    if (prRes.ok && prRes.data) setProposals(prRes.data.proposals);
    if (eRes.ok && eRes.data) setExecutions(eRes.data.executions);
  }, [bridge]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const handleInspectExecution = async (exec: TerminalExecutionRecord) => {
    setSelectedExec(exec);
    if (!bridge) return;
    const chRes = await bridge.getChanges(exec.execution_id);
    if (chRes.ok && chRes.data) setChanges(chRes.data.changes);
  };

  return (
    <section className="term-tools-panel" aria-label="Sandboxed Terminal Tools">
      <header className="term-header">
        <h3>Sandbox Availability</h3>
        <button
          type="button"
          className="tool-btn"
          onClick={() => void bridge?.probeSandboxBackends().then(refresh)}
        >
          Probe Backends
        </button>
      </header>

      {error && (
        <div className="tool-error" role="alert">
          {error}
        </div>
      )}

      <ul className="tool-list">
        {backends.map((b) => (
          <li key={b.backend_id} className="tool-item">
            <span>
              <strong>{b.backend_id}</strong> ({b.backend_type}) — {b.availability_state}
            </span>
            <span className="tool-muted">
              Security Level: {b.security_level} · Network Isolation:{" "}
              {b.network_isolation ? "Yes" : "No"}
            </span>
          </li>
        ))}
      </ul>

      <h3>Command Profiles</h3>
      <ul className="tool-list">
        {profiles.map((p) => (
          <li key={p.command_profile_id} className="tool-item">
            <span>
              <strong>{p.display_name}</strong> (<code>{p.command_profile_id}</code>)
            </span>
            <span className="tool-muted">
              Executable: {p.safe_executable_name} · Required: {p.required_security_level} · Mode:{" "}
              {p.default_sandbox_mode}
            </span>
          </li>
        ))}
      </ul>

      <h3>Command Proposals</h3>
      {proposals.length === 0 ? (
        <p className="tool-muted">No command proposals pending.</p>
      ) : (
        <ul className="tool-list">
          {proposals.map((prop) => (
            <li key={prop.command_proposal_id} className="tool-item">
              <span>
                <code>{prop.display_command}</code> ({prop.state})
              </span>
              <span className="tool-muted">
                Backend: {prop.sandbox_backend_id} ({prop.sandbox_security_level}) · Network:{" "}
                {prop.network_policy}
              </span>
              {prop.sandbox_security_level === "restricted-host-process" && (
                <span className="tool-error" role="alert">
                  Restricted host process: read-only capability probe only.
                </span>
              )}
              {prop.state === "awaiting-approval" && (
                <div className="tool-actions">
                  <button
                    type="button"
                    className="tool-btn tool-btn-primary"
                    onClick={() =>
                      void bridge
                        ?.approveProposal(prop.command_proposal_id, prop.revision)
                        .then((r) => {
                          if (!r.ok) setError(r.error ?? "Approve failed");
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
                      void bridge
                        ?.rejectProposal(prop.command_proposal_id, prop.revision)
                        .then(refresh)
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

      <h3>Execution History</h3>
      {executions.length === 0 ? (
        <p className="tool-muted">No terminal executions recorded.</p>
      ) : (
        <ul className="tool-list">
          {executions.map((ex) => (
            <li key={ex.execution_id}>
              <button
                type="button"
                className="tool-item"
                onClick={() => void handleInspectExecution(ex)}
              >
                <span>
                  {ex.command_profile_id} — {ex.state} (Exit: {ex.exit_code ?? "-"})
                </span>
                <span className="tool-muted">Cleanup: {ex.cleanup_status}</span>
              </button>
            </li>
          ))}
        </ul>
      )}

      {selectedExec && (
        <section className="term-console" aria-label="Execution Output">
          <h4>Execution {selectedExec.execution_id}</h4>
          <p className="tool-muted">
            Exit Code: {selectedExec.exit_code ?? "-"} · Truncated:{" "}
            {selectedExec.truncated ? "Yes" : "No"} · Cleanup: {selectedExec.cleanup_status}
          </p>
          <div role="region" aria-label="Standard Output">
            <strong>stdout</strong>
            <pre className="tool-manifest-pre" tabIndex={0}>
              {selectedExec.stdout_text || "(empty)"}
            </pre>
          </div>
          <div role="region" aria-label="Standard Error">
            <strong>stderr</strong>
            <pre className="tool-manifest-pre" tabIndex={0}>
              {selectedExec.stderr_text || "(empty)"}
            </pre>
          </div>
          {changes.length > 0 && (
            <div>
              <h5>Sandbox Changes ({changes.length})</h5>
              <button
                type="button"
                className="tool-btn tool-btn-primary"
                onClick={() => void bridge?.proposeImport(selectedExec.execution_id).then(refresh)}
              >
                Propose Workspace Import
              </button>
            </div>
          )}
        </section>
      )}
    </section>
  );
}
