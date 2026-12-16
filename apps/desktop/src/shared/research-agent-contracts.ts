export interface ResearchAgentSettings {
  settings_id: string;
  enabled: boolean;
  allow_browser_research: boolean;
  prefer_local_models: boolean;
  allow_external_with_approval: boolean;
  max_sources: number;
  max_pages_per_domain: number;
  max_public_domains: number;
  updated_at: string;
}

export interface ResearchAgentStatus {
  agent_id: string;
  display_name: string;
  agent_version: string;
  agent_category: string;
  enabled: boolean;
  enabled_by_default: boolean;
  allow_browser_research: boolean;
  local_first: boolean;
  capabilities_count: number;
  excluded_capabilities_count: number;
  skills_count: number;
  policy_version: string;
}
