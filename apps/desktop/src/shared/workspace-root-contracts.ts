export type WorkspaceRootState = "active" | "missing" | "unavailable" | "invalid" | "revoked";

export interface WorkspaceRootSelectionToken {
  selection_token: string;
  safe_name: string;
  expires_at: string;
}

export interface WorkspaceRootRecord {
  workspace_root_id: string;
  project_id: string;
  workspace_id: string | null;
  safe_name: string;
  platform: string;
  availability_state: WorkspaceRootState;
  policy_version: string;
  revision: number;
  created_at: string;
  updated_at: string;
  last_validated_at: string | null;
}

export interface RegisterWorkspaceRootRequest {
  project_id: string;
  workspace_id?: string;
  selection_token: string;
}
