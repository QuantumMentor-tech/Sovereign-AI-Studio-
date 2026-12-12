export interface GitProposalRecord {
  proposal_id: string;
  repository_id: string;
  operation_kind: string;
  state: string;
  safe_summary: string;
  expected_head: string | null;
  expected_branch: string | null;
  expected_repo_revision: number;
  payload_json: string;
  preview_json: string;
  risk_level: string;
  required_permissions_json: string;
  expires_at: string;
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface GitOperationRecord {
  operation_id: string;
  proposal_id: string;
  repository_id: string;
  operation_kind: string;
  state: string;
  authorization_grant_id: string;
  pre_head: string | null;
  post_head: string | null;
  failure_code: string | null;
  recovery_guidance: string | null;
  started_at: string;
  completed_at: string | null;
  created_at: string;
}
