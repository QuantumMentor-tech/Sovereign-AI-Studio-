export interface MarketingAgentSettings {
  settings_id: string;
  enabled: boolean;
  prefer_local_models: boolean;
  allow_external_with_approval: boolean;
  strict_ethical_marketing: boolean;
  updated_at: string;
}

export interface MarketingAgentStatus {
  agent_id: string;
  display_name: string;
  agent_version: string;
  agent_category: string;
  enabled: boolean;
  enabled_by_default: boolean;
  local_first: boolean;
  accounts_connected: boolean;
  capabilities_count: number;
  excluded_capabilities_count: number;
  skills_count: number;
  policy_version: string;
}
