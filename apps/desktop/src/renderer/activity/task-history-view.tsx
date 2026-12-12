import React from "react";
import type { TaskHistoryItem } from "../../shared/task-history-contracts.js";

export function TaskHistoryView({
  items,
  selectedTraceId,
  onSelect,
}: {
  items: TaskHistoryItem[];
  selectedTraceId: string | null;
  onSelect: (traceId: string) => void;
}) {
  return (
    <section className="act-history-list" aria-label="Task History">
      <h3 className="act-section-title">Task History</h3>
      {items.length === 0 ? (
        <p className="act-muted">No task traces recorded yet.</p>
      ) : (
        <ul className="act-list">
          {items.map((item) => (
            <li key={item.trace_id}>
              <button
                type="button"
                className={`act-item ${selectedTraceId === item.trace_id ? "is-selected" : ""}`}
                onClick={() => onSelect(item.trace_id)}
              >
                <span className="act-item-title">{item.safe_title || item.task_request_id}</span>
                <span className="act-item-meta">
                  {item.intent_category ?? "unknown"} · {item.route_type ?? "-"} · {item.status} ·
                  Warnings: {item.warning_count}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
