export interface SessionMemoryConflictRecord {
  conflict_id: string;
  session_id: string;
  memory_item_ids: string[];
  conflict_type: string;
  safe_summary: string;
  resolution_state: string;
  winning_item_id: string | null;
  created_at: string;
  resolved_at: string | null;
}
