export interface TraceSpanRecord {
  span_id: string;
  trace_id: string;
  parent_span_id: string | null;
  span_kind: string;
  entity_kind: string | null;
  entity_id: string | null;
  state: string;
  started_at: string;
  completed_at: string | null;
  duration_ms: number | null;
  failure_code: string | null;
  created_at: string;
}

export interface ObservabilityEventRecord {
  event_id: string;
  trace_id: string;
  span_id: string | null;
  parent_span_id: string | null;
  correlation_id: string;
  causation_event_id: string | null;
  event_category: string;
  event_type: string;
  severity: string;
  entity_kind: string | null;
  entity_id: string | null;
  safe_summary: string;
  safe_attributes_json: string;
  occurred_at: string;
  recorded_at: string;
  sequence_number: number;
  schema_version: string;
}

export interface StateTransitionRecord {
  transition_id: string;
  trace_id: string;
  entity_kind: string;
  entity_id: string;
  from_state: string;
  to_state: string;
  transition_reason_code: string;
  actor_kind: string;
  occurred_at: string;
  sequence_number: number;
}
