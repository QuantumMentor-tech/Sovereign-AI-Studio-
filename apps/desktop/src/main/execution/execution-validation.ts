import type { StartExecutionRequest, StepExecutionBinding } from "../../shared/execution-contracts.js";
import type { RollbackRequest } from "../../shared/rollback-contracts.js";

const SUPPORTED_KINDS = new Set([
  "local-model",
  "external-provider",
  "deterministic",
  "human-checkpoint",
]);

export function validateExecutionId(value: unknown, fieldName: string): string {
  if (typeof value !== "string" || value.trim().length === 0 || value.length > 120) {
    throw new Error(`Invalid ${fieldName}.`);
  }
  return value.trim();
}

export function validateStartExecutionRequest(raw: unknown): StartExecutionRequest {
  if (!raw || typeof raw !== "object") {
    throw new Error("Invalid start execution payload.");
  }
  const obj = raw as Record<string, unknown>;
  const planId = validateExecutionId(obj.plan_id, "plan_id");
  if (!Array.isArray(obj.step_bindings) || obj.step_bindings.length === 0 || obj.step_bindings.length > 100) {
    throw new Error("step_bindings must be a non-empty array.");
  }

  const bindings: StepExecutionBinding[] = obj.step_bindings.map((item) => {
    if (!item || typeof item !== "object") {
      throw new Error("Invalid step binding.");
    }
    const b = item as Record<string, unknown>;
    const kind = validateExecutionId(b.execution_kind, "execution_kind");
    if (!SUPPORTED_KINDS.has(kind)) {
      throw new Error(`Unsupported execution_kind '${kind}'.`);
    }
    const binding: StepExecutionBinding = {
      plan_step_id: validateExecutionId(b.plan_step_id, "plan_step_id"),
      selection_decision_id: validateExecutionId(b.selection_decision_id, "selection_decision_id"),
      authorization_grant_id: validateExecutionId(b.authorization_grant_id, "authorization_grant_id"),
      execution_kind: kind as StepExecutionBinding["execution_kind"],
    };
    if (b.input_overrides && typeof b.input_overrides === "object") {
      binding.input_overrides = b.input_overrides as Record<string, unknown>;
    }
    return binding;
  });

  const req: StartExecutionRequest = {
    plan_id: planId,
    step_bindings: bindings,
  };
  if (typeof obj.requested_by === "string" && obj.requested_by.trim().length > 0) {
    req.requested_by = obj.requested_by.trim();
  }
  if (typeof obj.dry_run === "boolean") {
    req.dry_run = obj.dry_run;
  }
  return req;
}

export function validateRollbackRequest(raw: unknown): RollbackRequest {
  if (!raw || typeof raw !== "object") {
    throw new Error("Invalid rollback payload.");
  }
  const obj = raw as Record<string, unknown>;
  const scope = obj.scope === "from-step" ? "from-step" : "full-run";
  const req: RollbackRequest = {
    execution_run_id: validateExecutionId(obj.execution_run_id, "execution_run_id"),
    scope,
  };
  if (typeof obj.target_step_id === "string" && obj.target_step_id.trim().length > 0) {
    req.target_step_id = obj.target_step_id.trim();
  }
  if (typeof obj.reason === "string" && obj.reason.trim().length > 0) {
    req.reason = obj.reason.trim().slice(0, 500);
  }
  return req;
}
