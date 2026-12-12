export interface TaskHistoryItem {
  trace_id: string;
  task_request_id: string;
  project_id: string | null;
  workspace_id: string | null;
  safe_title: string;
  intent_category: string | null;
  route_type: string | null;
  status: string;
  first_event_at: string;
  last_event_at: string;
  event_count: number;
  span_count: number;
  warning_count: number;
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface TaskHistoryQuery {
  project_id?: string;
  workspace_id?: string;
  status?: string;
  intent?: string;
  route_type?: string;
  limit?: number;
  offset?: number;
}
