import React, { useCallback, useEffect, useState } from "react";
import type {
  ExtensionAuditEventRecord,
  ExtensionQuarantineRecord,
} from "../../shared/extension-audit-contracts.js";
import type { ExtensionPoliciesSummary } from "../../shared/extension-contracts.js";
import type { McpServerRecord } from "../../shared/mcp-contracts.js";
import type { PluginPackageRecord } from "../../shared/plugin-contracts.js";

export function ExtensionsPanel() {
  const [policies, setPolicies] = useState<ExtensionPoliciesSummary | null>(null);
  const [servers, setServers] = useState<McpServerRecord[]>([]);
  const [plugins, setPlugins] = useState<PluginPackageRecord[]>([]);
  const [quarantine, setQuarantine] = useState<ExtensionQuarantineRecord[]>([]);
  const [audit, setAudit] = useState<ExtensionAuditEventRecord[]>([]);
  const [error, setError] = useState<string | null>(null);

  const extBridge = window.sovereign?.extensions;
  const mcpBridge = window.sovereign?.mcp;
  const pluginBridge = window.sovereign?.plugins;

  const refresh = useCallback(async () => {
    if (!extBridge || !mcpBridge || !pluginBridge) return;
    const [polRes, srvRes, plgRes, qRes, aRes] = await Promise.all([
      extBridge.getPolicies(),
      mcpBridge.listServers(),
      pluginBridge.list(),
      extBridge.listQuarantine(),
      extBridge.listAudit(),
    ]);
    if (polRes.ok && polRes.data) setPolicies(polRes.data);
    if (srvRes.ok && srvRes.data) setServers(srvRes.data.servers);
    if (plgRes.ok && plgRes.data) setPlugins(plgRes.data.plugins);
    if (qRes.ok && qRes.data) setQuarantine(qRes.data.quarantine);
    if (aRes.ok && aRes.data) setAudit(aRes.data.events);
  }, [extBridge, mcpBridge, pluginBridge]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const handleEnablePlugin = async (p: PluginPackageRecord) => {
    if (!pluginBridge) return;
    const res = await pluginBridge.enable(p.plugin_id, { expected_revision: p.revision });
    if (res.ok) await refresh();
    else setError(res.error ?? "Failed to enable plugin.");
  };

  const handleDisablePlugin = async (p: PluginPackageRecord) => {
    if (!pluginBridge) return;
    const res = await pluginBridge.disable(p.plugin_id, p.revision);
    if (res.ok) await refresh();
    else setError(res.error ?? "Failed to disable plugin.");
  };

  const handleRevokePlugin = async (p: PluginPackageRecord) => {
    if (!pluginBridge) return;
    const res = await pluginBridge.revoke(p.plugin_id, { expected_revision: p.revision });
    if (res.ok) await refresh();
    else setError(res.error ?? "Failed to revoke plugin.");
  };

  return (
    <section className="extensions-panel" aria-label="MCP Servers, Plugins, Permissions, and Audit">
      <header className="extensions-header">
        <h3>MCP Servers &amp; Sandboxed Plugins</h3>
        {policies && (
          <p className="tool-muted">
            MCP Versions: {policies.supported_mcp_versions.join(", ")} · Sampling: Disabled · Renderer Injection: Blocked
          </p>
        )}
      </header>
      {error && (
        <div className="tool-error" role="alert">
          {error}
        </div>
      )}

      <h4>MCP Servers ({servers.length})</h4>
      <ul className="tool-list">
        {servers.map((s) => (
          <li key={s.mcp_server_id} className="tool-item">
            <span>
              <strong>{s.display_name}</strong> ({s.transport_type} · {s.protocol_version}) — Trust: {s.trust_state} ·
              State: {s.lifecycle_state}
              {s.transport_type === "https-remote" ? " [External Network]" : ""}
            </span>
          </li>
        ))}
      </ul>

      <h4>Plugins ({plugins.length})</h4>
      <ul className="tool-list">
        {plugins.map((p) => (
          <li key={p.plugin_id} className="tool-item">
            <span>
              <strong>{p.display_name}</strong> v{p.current_version} by {p.publisher} — Signature:{" "}
              {p.signature_state} · State: {p.state} · Permissions: {p.permissions.join(", ") || "none"}
            </span>
            <div className="tool-actions">
              {p.state === "disabled" && (
                <button type="button" onClick={() => void handleEnablePlugin(p)}>
                  Enable
                </button>
              )}
              {p.state === "enabled" && (
                <button type="button" onClick={() => void handleDisablePlugin(p)}>
                  Disable
                </button>
              )}
              {p.state !== "revoked" && p.state !== "uninstalled" && (
                <button type="button" onClick={() => void handleRevokePlugin(p)}>
                  Revoke
                </button>
              )}
            </div>
          </li>
        ))}
      </ul>

      <h4>Quarantine ({quarantine.length})</h4>
      <ul className="tool-list">
        {quarantine.map((q) => (
          <li key={q.quarantine_id} className="tool-item">
            <span>
              <strong>{q.display_name}</strong> ({q.signature_state}) — {q.reason}
            </span>
          </li>
        ))}
      </ul>

      <h4>Extension Audit ({audit.length})</h4>
      <ul className="tool-list">
        {audit.map((a) => (
          <li key={a.audit_event_id} className="tool-item">
            <span>
              <strong>{a.event_type}</strong> — {a.subject_kind}:{a.subject_id}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
