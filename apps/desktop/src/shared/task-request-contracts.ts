/**
 * Shared normalized task request contracts (Phase 8 Step 44).
 * Renderer cannot supply hidden routing scores or mark a request safe by assertion.
 */

export type RequestOrigin =
  | 'session-composer'
  | 'dashboard-action'
  | 'workspace-action'
  | 'future-agent-request'
  | 'test-fixture';

export type RequestedOutputKind =
  | 'text-response'
  | 'structured-data'
  | 'code'
  | 'document-draft'
  | 'research-summary'
  | 'classification'
  | 'plan'
  | 'unknown';

export type TaskRequestStatus = 'active' | 'superseded' | 'archived';

export interface TaskRequestCreateInput {
  request_text: string;
  project_id?: string | null;
  workspace_id?: string | null;
  session_id?: string | null;
  request_origin?: RequestOrigin;
  requested_output_kind?: RequestedOutputKind;
  explicit_provider_preference?: string | null;
  explicit_local_preference?: boolean;
  allow_external_processing?: boolean;
}

export interface TaskRequestRecord {
  task_request_id: string;
  project_id: string | null;
  workspace_id: string | null;
  session_id: string | null;
  request_origin: RequestOrigin;
  request_text: string;
  requested_output_kind: RequestedOutputKind;
  explicit_provider_preference: string | null;
  explicit_local_preference: boolean;
  allow_external_processing: boolean;
  status: TaskRequestStatus;
  revision: number;
  created_at: string;
  updated_at: string;
}
