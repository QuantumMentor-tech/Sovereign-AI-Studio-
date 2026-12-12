export interface CommandProfileRecord {
  command_profile_id: string;
  display_name: string;
  safe_executable_name: string;
  version: string;
  required_security_level: string;
  default_sandbox_mode: "read-only" | "ephemeral-write";
  risk_level: string;
  requires_high_risk_confirm: boolean;
  description: string;
}
