import React, { useState } from "react";
import type {
  ToolCompatibilityRecord,
  ToolSummary,
  ToolValidationRecord,
} from "../../shared/tool-contracts.js";
import type { ToolVersionRecord } from "../../shared/tool-manifest-contracts.js";

export function ToolDetailPanel({
  tool,
  versions,
  compatibility,
  validation,
  onEnable,
  onDisable,
  onValidate,
}: {
  tool: ToolSummary | null;
  versions: ToolVersionRecord[];
  compatibility: ToolCompatibilityRecord | null;
  validation: ToolValidationRecord | null;
  onEnable: (toolId: string, revision: number) => void;
  onDisable: (toolId: string, revision: number) => void;
  onValidate: (toolId: string) => void;
}) {
  const [showManifestJson, setShowManifestJson] = useState(false);

  if (!tool) {
    return (
      <section className="tool-detail-panel">
        <p className="tool-muted">Select a tool to inspect protocol, permissions, and sandbox requirements.</p>
      </section>
    );
  }

  return (
    <section className="tool-detail-panel" aria-label="Tool Details">
      <header className="tool-detail-header">
        <div>
          <h3>{tool.display_name}</h3>
          <p className="tool-muted">
            <code>{tool.tool_id}</code> · v{tool.current_version} · Protocol {tool.protocol_version}
          </p>
        </div>
        <div className="tool-actions">
          {tool.enabled ? (
            <button
              type="button"
              className="tool-btn tool-btn-warn"
              onClick={() => onDisable(tool.tool_id, tool.revision)}
            >
              Disable Tool
            </button>
          ) : (
            <button
              type="button"
              className="tool-btn tool-btn-primary"
              onClick={() => onEnable(tool.tool_id, tool.revision)}
            >
              Enable Tool
            </button>
          )}
          <button
            type="button"
            className="tool-btn"
            onClick={() => onValidate(tool.tool_id)}
          >
            Validate Manifest
          </button>
        </div>
      </header>

      <p>{tool.description}</p>

      <dl className="tool-dl">
        <dt>Availability Status</dt>
        <dd>{tool.status}</dd>
        <dt>Category</dt>
        <dd>{tool.category}</dd>
        <dt>Risk Level</dt>
        <dd>{tool.risk_level}</dd>
        <dt>Side-Effect Class</dt>
        <dd>{tool.side_effect_class}</dd>
        <dt>Sandbox Profile</dt>
        <dd>{tool.sandbox_profile}</dd>
        <dt>Permissions</dt>
        <dd>{tool.required_permissions.join(", ") || "None"}</dd>
        <dt>Capabilities</dt>
        <dd>{tool.capabilities.join(", ") || "None"}</dd>
        <dt>Idempotency / Rollback / Cancellation</dt>
        <dd>
          {tool.idempotency} / {tool.rollback_support} / {tool.cancellation_policy}
        </dd>
        {compatibility && (
          <>
            <dt>Compatibility</dt>
            <dd>{compatibility.status}</dd>
          </>
        )}
        {validation && (
          <>
            <dt>Last Validation</dt>
            <dd>
              {validation.valid ? "Valid" : "Invalid"} (Checksum{" "}
              {validation.checksum_matched ? "matched" : "mismatch"})
            </dd>
          </>
        )}
      </dl>

      {versions.length > 0 && (
        <div className="tool-versions">
          <h4>Version History</h4>
          <ul>
            {versions.map((v) => (
              <li key={v.tool_version_id}>
                v{v.version} (Protocol {v.protocol_version}) — {v.status} ·{" "}
                <code>{v.manifest_checksum.slice(0, 12)}...</code>
              </li>
            ))}
          </ul>
        </div>
      )}

      {tool.manifest && (
        <div className="tool-manifest-box">
          <button
            type="button"
            className="tool-btn"
            onClick={() => setShowManifestJson((prev) => !prev)}
          >
            {showManifestJson ? "Hide Manifest JSON" : "View Read-Only Manifest JSON"}
          </button>
          {showManifestJson && (
            <pre className="tool-manifest-pre" tabIndex={0}>
              {JSON.stringify(tool.manifest, null, 2)}
            </pre>
          )}
        </div>
      )}
    </section>
  );
}
