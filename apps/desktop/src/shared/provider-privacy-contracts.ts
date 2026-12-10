/**
 * Shared provider privacy & outbound preview contracts (Step 43).
 */

export type PrivacyPolicyState =
  | 'local-only'
  | 'ask-before-external'
  | 'external-allowed'
  | 'external-blocked';

export type ConsentScope = 'once' | 'this-session' | 'this-provider';

export interface ExternalGatewayState {
  state_id: string;
  external_providers_enabled: boolean;
  privacy_policy_state: PrivacyPolicyState;
  emergency_stopped: boolean;
  max_concurrent_global: number;
  max_concurrent_per_provider: number;
  max_queued_requests: number;
  revision: number;
  updated_at: string;
}

export interface ConcurrencySnapshot {
  active_global: number;
  active_by_provider: Record<string, number>;
  queued_requests: number;
  max_concurrent_global: number;
  max_concurrent_per_provider: number;
  max_queued_requests: number;
}

export interface GatewaySecurityStateResponse {
  state: ExternalGatewayState;
  concurrency: ConcurrencySnapshot;
}

export interface PrivacyConsentRecord {
  consent_id: string;
  provider_id: string;
  session_id: string | null;
  scope: ConsentScope;
  data_categories: string[];
  granted_at: string;
  expires_at: string | null;
  revision: number;
}

export interface SecretFinding {
  finding_type: string;
  location: string;
  severity: 'high' | 'medium';
  redacted_hint: string;
}

export interface PathFinding {
  location: string;
  redacted_placeholder: string;
}

export interface OutboundPayloadPreview {
  provider_id: string;
  provider_model_id: string;
  system_instruction_included: boolean;
  message_count: number;
  estimated_input_tokens: number;
  max_output_tokens: number;
  estimated_cost_minor_units: number | null;
  currency: string | null;
  cost_confidence: 'provider-reported' | 'calculated' | 'estimated' | 'unknown';
  secret_findings: SecretFinding[];
  path_findings: PathFinding[];
  blocked_reasons: string[];
  warnings: string[];
  requires_consent: boolean;
  consent_granted: boolean;
}

export interface PolicyAuditEventRecord {
  audit_id: string;
  event_type: string;
  provider_id: string | null;
  provider_model_id: string | null;
  request_id: string | null;
  detail_code: string | null;
  created_at: string;
}
