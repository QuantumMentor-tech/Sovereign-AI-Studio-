export interface WritingAgentSettings {
  settings_id: string;
  enabled: boolean;
  prefer_local_models: boolean;
  allow_external_with_approval: boolean;
  require_outline_for_long_form: boolean;
  max_quote_words: number;
  updated_at: string;
}

export interface WritingAgentStatus {
  agent_id: string;
  display_name: string;
  agent_version: string;
  agent_category: string;
  enabled: boolean;
  enabled_by_default: boolean;
  local_first: boolean;
  capabilities_count: number;
  publication_blocklist_count: number;
  skills_count: number;
  policy_version: string;
}
