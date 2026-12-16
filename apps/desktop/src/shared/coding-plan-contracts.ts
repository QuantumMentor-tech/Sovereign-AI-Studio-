export interface CodingPlanRevision {
  revision_id: string;
  plan_id: string;
  task_id: string;
  revision_number: number;
  objective: string;
  assumptions: string[];
  affected_components: string[];
  files_to_read: string[];
  files_to_modify: string[];
  files_to_create: string[];
  files_to_quarantine: string[];
  architecture_impact: string;
  data_impact: string;
  security_impact: string;
  ui_impact: string;
  dependency_impact: string;
  tests: string[];
  rollback_plan: string;
  stop_conditions: string[];
  cited_instructions: string[];
  created_at: string;
}

export interface CodingPlanRecord {
  plan_id: string;
  task_id: string;
  current_revision: number;
  status: string;
  decision_reason?: string | null;
  decided_at?: string | null;
  revision: CodingPlanRevision;
  created_at: string;
  updated_at: string;
}
