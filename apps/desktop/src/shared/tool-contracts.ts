export interface ToolSummary {
  tool_id: string;
  display_name: string;
  description: string;
  category: string;
  current_version: string;
  protocol_version: string;
  status: string;
  enabled: boolean;
  revision: number;
  risk_level: string;
  side_effect_class: string;
  sandbox_profile: string;
  capabilities: string[];
  required_permissions: string[];
  idempotency: string;
  rollback_support: string;
  cancellation_policy: string;
  timeout_policy: Record<string, number>;
  created_by: string;
  manifest?: Record<string, unknown>;
}

export interface ToolCompatibilityRecord {
  compatibility_id: string;
  tool_id: string;
  version: string;
  status: "compatible" | "compatible-with-warning" | "incompatible" | "unknown";
  reasons_json: string;
  evaluated_at: string;
}

export interface ToolValidationRecord {
  validation_id: string;
  tool_id: string;
  version: string;
  valid: boolean;
  checksum_matched: boolean;
  errors_json: string;
  validated_at: string;
}

export interface ToolRegistryHealth {
  protocol_version: string;
  total_tools: number;
  enabled_tools: number;
  valid_tools: number;
  invalid_tools: number;
  unavailable_tools: number;
  health_status: "healthy" | "degraded";
}

export interface ToolInvocationRecord {
  invocation_id: string;
  tool_id: string;
  tool_version: string;
  execution_run_id: string | null;
  execution_run_step_id: string | null;
  authorization_grant_id: string | null;
  state: string;
  input_digest: string | null;
  output_size_bytes: number | null;
  started_at: string | null;
  completed_at: string | null;
  failure_code: string | null;
  trace_id: string | null;
  span_id: string | null;
  created_at: string;
}
