import React, { useEffect } from "react";
import { useTools } from "./tools-context.js";
import { ToolRegistryList } from "./tool-registry-list.js";
import { ToolDetailPanel } from "./tool-detail-panel.js";
import "../styles/tools.css";

export function ToolsView() {
  const {
    tools,
    selectedTool,
    versions,
    compatibility,
    validation,
    protocol,
    health,
    loading,
    error,
    refreshAll,
    selectTool,
    enableTool,
    disableTool,
    validateTool,
  } = useTools();

  useEffect(() => {
    void refreshAll();
  }, [refreshAll]);

  return (
    <div className="tools-root" data-testid="tools-view">
      <header className="tools-header">
        <div>
          <h2>Unified Tool Registry</h2>
          {protocol && (
            <p className="tool-muted">
              Protocol v{protocol.tool_protocol_version} · Active Executors:{" "}
              {protocol.active_executor_kinds.join(", ")}
            </p>
          )}
        </div>
        {health && (
          <div className="tools-health-badge">
            Registry: {health.health_status} ({health.enabled_tools}/{health.total_tools} enabled)
          </div>
        )}
      </header>

      {error && (
        <div className="tool-error" role="alert">
          {error}
        </div>
      )}
      {loading && <p className="tool-muted">Loading tool registry...</p>}

      <div className="tools-grid">
        <ToolRegistryList
          tools={tools}
          selectedToolId={selectedTool?.tool_id ?? null}
          onSelect={(id) => void selectTool(id)}
        />
        <ToolDetailPanel
          tool={selectedTool}
          versions={versions}
          compatibility={compatibility}
          validation={validation}
          onEnable={(id, rev) => void enableTool(id, rev)}
          onDisable={(id, rev) => void disableTool(id, rev)}
          onValidate={(id) => void validateTool(id)}
        />
      </div>
    </div>
  );
}
