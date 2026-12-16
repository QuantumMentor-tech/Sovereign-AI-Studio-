import type { ProjectMemoryStalenessState } from "./project-memory-contracts.js";

export interface ProjectMemoryStalenessCheckRecord {
  check_id: string;
  project_id: string;
  project_memory_id: string;
  previous_state: ProjectMemoryStalenessState;
  new_state: ProjectMemoryStalenessState;
  reason: string;
  referenced_repo_rev: string | null;
  current_repo_rev: string | null;
  referenced_artifact_rev: string | null;
  current_artifact_rev: string | null;
  checked_at: string;
}
