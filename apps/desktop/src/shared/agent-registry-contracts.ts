/**
 * Shared Agent Registry contracts (Phase 8 Step 46).
 * Declarative metadata only — no execution methods or arbitrary permissions.
 */

export type AgentCategory = 'general' | 'development' | 'writing' | 'business' | 'research' | 'marketing';
export type AgentStatus = 'enabled' | 'disabled' | 'unavailable' | 'invalid' | 'deprecated';
export type AgentRiskLevel = 'low' | 'moderate' | 'high' | 'critical';
export type HumanReviewPolicy =
  | 'always'
  | 'before-external-action'
  | 'before-persistent-change'
  | 'before-publication'
  | 'before-send'
  | 'risk-based';
export type AssignmentType = 'required' | 'optional' | 'recommended';
export type CompatibilityResult = 'compatible' | 'compatible-with-warning' | 'incompatible' | 'unknown';

export interface AgentDefinitionRecord {
  agent_id: string;
  display_name: string;
  description: string;
  agent_category: AgentCategory;
  current_version: string;
  status: AgentStatus;
  risk_level: AgentRiskLevel;
  human_review_policy: HumanReviewPolicy;
  created_by: string;
  created_at: string;
  updated_at: string;
  enabled: boolean;
  enable_revision: number;
  manifest: Record<string, unknown>;
  manifest_checksum: string;
}

export interface AgentVersionRecord {
  agent_version_id: string;
  agent_id: string;
  version: string;
  manifest_json: string;
  manifest_checksum: string;
  status: string;
  created_at: string;
  superseded_at: string | null;
}

export interface AgentSkillAssignmentRecord {
  assignment_id: string;
  agent_id: string;
  agent_version: string;
  skill_id: string;
  skill_version: string;
  assignment_type: AssignmentType;
  enabled: boolean;
  configuration: Record<string, unknown>;
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface CompatibilityEvaluationRecord {
  entity_kind: 'agent' | 'skill' | 'assignment';
  entity_id: string;
  result: CompatibilityResult;
  reasons: string[];
  warnings: string[];
}
