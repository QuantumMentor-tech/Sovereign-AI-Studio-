export interface ChangeProposalItemRecord {
  item_id: string;
  change_proposal_id: string;
  relative_path: string;
  destination_relative_path: string | null;
  item_action: string;
  old_digest: string | null;
  new_digest: string | null;
  unified_diff: string | null;
  changed_line_count: number;
}

export interface ChangeProposalRecord {
  change_proposal_id: string;
  workspace_root_id: string;
  operation_kind: string;
  state: string;
  safe_summary: string;
  risk_level: string;
  required_permissions_json: string;
  expected_revisions_json: string;
  preview_json: string;
  expires_at: string;
  revision: number;
  created_at: string;
  updated_at: string;
  items: ChangeProposalItemRecord[];
}

export interface ChangeOperationRecord {
  change_operation_id: string;
  change_proposal_id: string;
  workspace_root_id: string;
  operation_kind: string;
  relative_path: string;
  state: string;
  authorization_grant_id: string;
  snapshot_id: string | null;
  pre_digest: string | null;
  post_digest: string | null;
  started_at: string;
  completed_at: string | null;
  failure_code: string | null;
  created_at: string;
}
