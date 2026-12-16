export type GeneralAssistantTaskMode =
  | "conversation"
  | "clarification"
  | "direct-answer"
  | "memory-assisted"
  | "project-assisted"
  | "rag-assisted"
  | "planning"
  | "tool-proposal"
  | "approved-tool-execution"
  | "specialist-recommendation"
  | "unsupported"
  | "policy-blocked";

export type GeneralAssistantExecutionTarget = "local" | "external-approved" | "none";

export interface GeneralAssistantStatus {
  agent_id: string;
  display_name: string;
  agent_version: string;
  agent_category: string;
  enabled: boolean;
  enabled_by_default: boolean;
  local_first: boolean;
  capabilities_count: number;
  skills_count: number;
  policy_version: string;
}

export interface GeneralAssistantSettings {
  settings_id: string;
  enabled: boolean;
  default_mode_preference: string;
  prefer_local_models: boolean;
  allow_external_with_approval: boolean;
  allow_session_memory_default: boolean;
  allow_long_term_memory_default: boolean;
  allow_project_memory_default: boolean;
  allow_rag_default: boolean;
  allow_tool_proposals_default: boolean;
  clarification_threshold: number;
  max_plan_steps: number;
  strict_high_risk_boundaries: boolean;
  updated_at: string;
}

export interface GeneralAssistantSessionState {
  assistant_session_id: string;
  session_id: string;
  project_id?: string | null;
  workspace_id?: string | null;
  agent_id: string;
  agent_version: string;
  last_mode: GeneralAssistantTaskMode;
  last_response_id?: string | null;
  active_plan_id?: string | null;
  pending_clarification_id?: string | null;
  pending_proposal_count: number;
  status: string;
  created_at: string;
  updated_at: string;
}
