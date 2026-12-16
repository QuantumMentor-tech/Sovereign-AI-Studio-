import type { CodingTaskState } from "./coding-agent-contracts.js";

export interface CodingReviewRecord {
  review_id: string;
  task_id: string;
  review_kind: string;
  checklist: Record<string, unknown>;
  uncertainty_notes: string[];
  independent_package?: Record<string, unknown> | null;
  self_approved: boolean;
  created_at: string;
}

export interface CodingCompletionReport {
  report_id: string;
  task_id: string;
  summary: string;
  changed_files: string[];
  test_run_ids: string[];
  git_proposals: Array<Record<string, unknown>>;
  warnings: string[];
  limitations: string[];
  rollback_note: string;
  state: CodingTaskState;
  created_at: string;
}
