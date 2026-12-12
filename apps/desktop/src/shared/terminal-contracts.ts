export interface CreateCommandProposalRequest {
  workspace_root_id: string;
  command_profile_id: string;
  logical_arguments?: Record<string, unknown>;
  working_directory_relative?: string;
  sandbox_mode?: "read-only" | "ephemeral-write";
}

export interface CommandProposalRecord {
  command_proposal_id: string;
  workspace_root_id: string;
  command_profile_id: string;
  command_profile_version: string;
  safe_executable_name: string;
  logical_arguments_json: string;
  display_command: string;
  sandbox_backend_id: string;
  sandbox_security_level: string;
  sandbox_mode: string;
  network_policy: string;
  resource_limits_json: string;
  working_directory_relative: string;
  risk_level: string;
  state: string;
  expires_at: string;
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface TerminalExecutionRecord {
  execution_id: string;
  command_proposal_id: string;
  workspace_root_id: string;
  command_profile_id: string;
  sandbox_backend_id: string;
  sandbox_security_level: string;
  sandbox_mode: string;
  authorization_grant_id: string;
  state: string;
  exit_code: number | null;
  failure_code: string | null;
  stdout_text: string;
  stderr_text: string;
  stdout_bytes: number;
  stderr_bytes: number;
  truncated: boolean;
  cleanup_status: string;
  duration_ms: number;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
}

export interface SandboxDetectedChange {
  change_kind: "created" | "modified" | "removed";
  relative_path: string;
  old_digest: string | null;
  new_digest: string | null;
}
