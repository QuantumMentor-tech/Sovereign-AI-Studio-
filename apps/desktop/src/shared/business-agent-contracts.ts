export interface BusinessAgentSettings {
  settings_id: string;
  enabled: boolean;
  prefer_local_models: boolean;
  allow_external_with_approval: boolean;
  require_recipient_review: boolean;
  block_restricted_external: boolean;
  updated_at: string;
}

export interface BusinessAgentStatus {
  agent_id: string;
  display_name: string;
  agent_version: string;
  agent_category: string;
  enabled: boolean;
  enabled_by_default: boolean;
  local_first: boolean;
  mailbox_connected: boolean;
  capabilities_count: number;
  excluded_capabilities_count: number;
  skills_count: number;
  policy_version: string;
}
