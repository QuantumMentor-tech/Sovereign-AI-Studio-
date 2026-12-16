import type {
  GeneralAssistantExecutionTarget,
  GeneralAssistantTaskMode,
} from "./general-assistant-contracts.js";
import type { GeneralAssistantToolProposal } from "./general-assistant-action-contracts.js";

export interface GeneralAssistantRespondRequest {
  session_id: string;
  prompt: string;
  project_id?: string | null;
  workspace_id?: string | null;
  session_instructions?: string | null;
  requested_mode?: GeneralAssistantTaskMode | null;
  allow_session_memory?: boolean;
  allow_long_term_memory?: boolean;
  allow_project_memory?: boolean;
  allow_rag?: boolean;
  collection_ids?: string[];
  allow_tool_proposals?: boolean;
  prefer_local?: boolean;
  external_approved?: boolean;
  external_provider_id?: string | null;
  preferred_model_id?: string | null;
}

export interface SpecialistRecommendation {
  specialist_id: string;
  display_name: string;
  available: boolean;
  planned_step: string;
  reason: string;
}

export interface GeneralAssistantModeDecision {
  decision_id: string;
  assistant_session_id: string;
  session_id: string;
  response_id?: string | null;
  selected_mode: GeneralAssistantTaskMode;
  candidate_modes: GeneralAssistantTaskMode[];
  confidence: number;
  rationale_code: string;
  requires_human_approval: boolean;
  high_risk_domain?: string | null;
  created_at: string;
}

export interface GeneralAssistantResponse {
  response_id: string;
  assistant_session_id: string;
  session_id: string;
  project_id?: string | null;
  workspace_id?: string | null;
  task_mode: GeneralAssistantTaskMode;
  status: string;
  execution_target: GeneralAssistantExecutionTarget;
  model_id?: string | null;
  provider_id?: string | null;
  answer_text: string;
  answer_summary: string;
  uncertainty_note?: string | null;
  high_risk_domain?: string | null;
  specialist_recommendation?: SpecialistRecommendation | null;
  clarification_questions: string[];
  plan_steps: Array<Record<string, unknown>>;
  tool_proposals: GeneralAssistantToolProposal[];
  memory_used_count: number;
  source_used_count: number;
  citation_count: number;
  citations: Array<Record<string, unknown>>;
  validation_passed: boolean;
  validation_issues: string[];
  mode_decision?: GeneralAssistantModeDecision | null;
  prompt_stack_layers: string[];
  created_at: string;
}
