export type GeneralAssistantProposalStatus =
  | "pending_approval"
  | "approved"
  | "rejected"
  | "executed"
  | "failed";

export interface GeneralAssistantToolProposal {
  proposal_id: string;
  assistant_session_id: string;
  session_id: string;
  response_id?: string | null;
  tool_id: string;
  action_type: string;
  risk_level: string;
  scope_summary: string;
  parameters_redacted: Record<string, unknown>;
  preview_summary: string;
  reversible: boolean;
  status: GeneralAssistantProposalStatus;
  decision_reason?: string | null;
  decided_at?: string | null;
  executed_at?: string | null;
  created_at: string;
}
