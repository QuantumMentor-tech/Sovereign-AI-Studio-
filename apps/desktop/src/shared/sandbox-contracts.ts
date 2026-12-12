export type SandboxSecurityLevel =
  | "verified-isolated"
  | "restricted-host-process"
  | "unavailable";

export interface SandboxBackendRecord {
  backend_id: string;
  backend_type: string;
  security_level: SandboxSecurityLevel;
  version: string;
  platform: string;
  filesystem_isolation: boolean;
  network_isolation: boolean;
  process_isolation: boolean;
  resource_limits: boolean;
  workspace_snapshot_support: boolean;
  change_detection_support: boolean;
  availability_state: string;
  safe_warnings_json: string;
  last_probe_at: string;
}
