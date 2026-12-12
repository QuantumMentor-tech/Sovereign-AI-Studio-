import React from "react";
import type { ToolSummary } from "../../shared/tool-contracts.js";

export function ToolRegistryList({
  tools,
  selectedToolId,
  onSelect,
}: {
  tools: ToolSummary[];
  selectedToolId: string | null;
  onSelect: (toolId: string) => void;
}) {
  return (
    <aside className="tool-list-panel" aria-label="Tool Registry">
      <h3 className="tool-section-title">Registered Tools</h3>
      {tools.length === 0 ? (
        <p className="tool-muted">No tools registered.</p>
      ) : (
        <ul className="tool-list">
          {tools.map((t) => (
            <li key={t.tool_id}>
              <button
                type="button"
                className={`tool-item ${selectedToolId === t.tool_id ? "is-selected" : ""}`}
                onClick={() => onSelect(t.tool_id)}
              >
                <span className="tool-item-name">{t.display_name}</span>
                <span className="tool-item-meta">
                  {t.tool_id} · v{t.current_version} · {t.status} · Risk: {t.risk_level}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </aside>
  );
}
