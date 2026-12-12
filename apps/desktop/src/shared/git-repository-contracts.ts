export type GitRepositoryState =
  | "active"
  | "missing"
  | "invalid"
  | "unsupported"
  | "conflicted"
  | "locked"
  | "revoked";

export interface GitRepositoryRecord {
  repository_id: string;
  workspace_root_id: string;
  project_id: string;
  workspace_id: string | null;
  safe_name: string;
  relative_repository_root: string;
  repository_state: GitRepositoryState;
  current_branch: string | null;
  head_commit: string | null;
  git_version: string | null;
  policy_version: string;
  revision: number;
  created_at: string;
  updated_at: string;
  last_validated_at: string | null;
}
