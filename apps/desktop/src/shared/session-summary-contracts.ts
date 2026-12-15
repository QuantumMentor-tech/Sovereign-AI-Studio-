export interface SessionSummaryRecord {
  summary_id: string;
  session_id: string;
  covered_message_start: number;
  covered_message_end: number;
  summary_text: string;
  key_decisions: string[];
  key_constraints: string[];
  unresolved_questions: string[];
  active_action_items: string[];
  source_message_ids: string[];
  summarizer_kind: string;
  summary_revision: number;
  superseded: boolean;
  created_at: string;
}
