import type { ProjectMemoryScopeType } from "./project-memory-contracts.js";

export type ArchitectureDecisionStatus = "proposed" | "accepted" | "deprecated" | "superseded" | "rejected";

export interface ProjectArchitectureDecisionRecord {
  decision_id: string;
  project_id: string;
  scope_type: ProjectMemoryScopeType;
  workspace_id: string | null;
  repository_id: string | null;
  title: string;
  status: ArchitectureDecisionStatus;
  context: string;
  decision: string;
  consequences: string;
  alternatives: string[];
  related_artifacts: string[];
  related_repositories: string[];
  approved_by_user: boolean;
  effective_at: string | null;
  superseded_by: string | null;
  revision: number;
  created_at: string;
  updated_at: string;
}
