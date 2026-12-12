export interface GitStatusEntry {
  relative_path: string;
  index_state: string;
  worktree_state: string;
  conflict_state: boolean;
  renamed_from: string | null;
  binary: boolean;
  protected: boolean;
}

export interface GitBranchRecord {
  name: string;
  short_commit: string;
  is_current: boolean;
}

export interface GitCommitRecord {
  commit_id: string;
  short_commit_id: string;
  author_display_name: string;
  author_email_redacted: string;
  authored_at: string;
  committed_at: string;
  subject: string;
  parent_commit_ids: string[];
}
