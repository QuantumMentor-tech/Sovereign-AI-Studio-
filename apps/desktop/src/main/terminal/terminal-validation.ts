import type { CreateCommandProposalRequest } from "../../shared/terminal-contracts.js";

export function validateTermId(value: unknown, fieldName: string): string {
  if (typeof value !== "string" || value.trim().length === 0 || value.length > 120) {
    throw new Error(`Invalid ${fieldName}.`);
  }
  return value.trim();
}

export function validateTermRevision(value: unknown): number {
  if (typeof value !== "number" || !Number.isInteger(value) || value < 1) {
    throw new Error("expectedRevision must be a positive integer.");
  }
  return value;
}

export function validateCreateCommandProposal(raw: unknown): CreateCommandProposalRequest {
  if (!raw || typeof raw !== "object") {
    throw new Error("Invalid command proposal payload.");
  }
  const obj = raw as Record<string, unknown>;
  if ("raw_command" in obj || "raw_argv" in obj || "environment_overrides" in obj) {
    throw new Error("Raw commands, raw argv, and environment overrides are prohibited.");
  }
  const req: CreateCommandProposalRequest = {
    workspace_root_id: validateTermId(obj.workspace_root_id, "workspace_root_id"),
    command_profile_id: validateTermId(obj.command_profile_id, "command_profile_id"),
  };
  if (obj.logical_arguments && typeof obj.logical_arguments === "object") {
    req.logical_arguments = obj.logical_arguments as Record<string, unknown>;
  }
  if (typeof obj.working_directory_relative === "string") {
    req.working_directory_relative = obj.working_directory_relative;
  }
  if (obj.sandbox_mode === "read-only" || obj.sandbox_mode === "ephemeral-write") {
    req.sandbox_mode = obj.sandbox_mode;
  }
  return req;
}
