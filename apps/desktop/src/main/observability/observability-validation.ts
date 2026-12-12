import type { UpdateRetentionPolicyRequest } from "../../shared/observability-contracts.js";
import type { TaskHistoryQuery } from "../../shared/task-history-contracts.js";

export function validateObsId(value: unknown, fieldName: string): string {
  if (typeof value !== "string" || value.trim().length === 0 || value.length > 120) {
    throw new Error(`Invalid ${fieldName}.`);
  }
  return value.trim();
}

export function validateTaskHistoryQuery(raw: unknown): TaskHistoryQuery {
  if (!raw || typeof raw !== "object") return {};
  const obj = raw as Record<string, unknown>;
  const q: TaskHistoryQuery = {};
  if (typeof obj.project_id === "string" && obj.project_id.trim()) q.project_id = obj.project_id.trim();
  if (typeof obj.workspace_id === "string" && obj.workspace_id.trim()) q.workspace_id = obj.workspace_id.trim();
  if (typeof obj.status === "string" && obj.status.trim()) q.status = obj.status.trim();
  if (typeof obj.intent === "string" && obj.intent.trim()) q.intent = obj.intent.trim();
  if (typeof obj.route_type === "string" && obj.route_type.trim()) q.route_type = obj.route_type.trim();
  if (typeof obj.limit === "number" && obj.limit >= 1 && obj.limit <= 100) q.limit = Math.floor(obj.limit);
  if (typeof obj.offset === "number" && obj.offset >= 0) q.offset = Math.floor(obj.offset);
  return q;
}

function validateDays(val: unknown, name: string): number {
  if (typeof val !== "number" || !Number.isFinite(val) || val < 7 || val > 365) {
    throw new Error(`${name} must be between 7 and 365 days.`);
  }
  return Math.floor(val);
}

export function validateRetentionPolicyRequest(raw: unknown): UpdateRetentionPolicyRequest {
  if (!raw || typeof raw !== "object") {
    throw new Error("Invalid retention policy payload.");
  }
  const obj = raw as Record<string, unknown>;
  return {
    task_history_days: validateDays(obj.task_history_days, "task_history_days"),
    security_audit_days: validateDays(obj.security_audit_days, "security_audit_days"),
    performance_metrics_days: validateDays(obj.performance_metrics_days, "performance_metrics_days"),
    completed_events_days: validateDays(obj.completed_events_days, "completed_events_days"),
    failed_events_days: validateDays(obj.failed_events_days, "failed_events_days"),
  };
}
