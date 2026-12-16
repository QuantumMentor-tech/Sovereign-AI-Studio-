import type { CodingRiskCategory } from "./coding-agent-contracts.js";

export type CodingChangeOperation = "modify" | "create" | "move" | "quarantine";
export type CodingChangeStatus = "pending_approval" | "approved" | "rejected" | "applied";

export interface CodingChangeItem {
  change_id: string;
  change_set_id: string;
  task_id: string;
  relative_path: string;
  operation: CodingChangeOperation;
  current_revision: string;
  proposed_revision: string;
  diff_text: string;
  diff_lines: number;
  reason: string;
  risk_category: CodingRiskCategory;
  related_tests: string[];
  step52_proposal_id?: string | null;
  status: CodingChangeStatus;
  decision_reason?: string | null;
  decided_at?: string | null;
  applied_at?: string | null;
  created_at: string;
}
