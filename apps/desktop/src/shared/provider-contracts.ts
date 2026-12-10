/**
 * Unified External LLM Provider contracts — Step 38.
 * Renderer never receives credentials, never performs provider HTTP,
 * and never receives raw provider payloads.
 */

export type ProviderAvailabilityState =
  | 'not-configured'
  | 'available'
  | 'unavailable'
  | 'degraded'
  | 'rate-limited'
  | 'unknown';

export type ProviderErrorCategory =
  | 'provider-authentication-failed'
  | 'provider-permission-denied'
  | 'provider-model-not-found'
  | 'provider-rate-limited'
  | 'provider-quota-exhausted'
  | 'provider-content-blocked'
  | 'provider-invalid-request'
  | 'provider-timeout'
  | 'provider-unavailable'
  | 'provider-protocol-error'
  | 'provider-response-too-large'
  | 'provider-stream-interrupted'
  | 'provider-internal-error';

export interface ProviderCapabilities {
  text_generation: boolean;
  streaming_text_generation: boolean;
  model_discovery: boolean;
  system_instructions: boolean;
  usage_metadata: boolean;
  json_output_when_supported: boolean;
  disabled_capabilities: string[];
}

export interface ProviderRecord {
  provider_id: string;
  display_name: string;
  enabled: boolean;
  availability_state: ProviderAvailabilityState;
  credential_configured: boolean;
  api_surface_version: string | null;
  last_probe_at: string | null;
  last_probe_error_code: string | null;
  capabilities: ProviderCapabilities;
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface NormalizedProviderModel {
  provider_id: string;
  provider_model_id: string;
  display_name: string;
  description: string | null;
  input_token_limit: number | null;
  output_token_limit: number | null;
  supported_generation_modes: string[];
  streaming_supported: boolean | null;
  system_instruction_supported: boolean | null;
  json_output_supported: boolean | null;
  status: string;
  catalog_revision: number;
  discovered_at: string | null;
}

export interface ProviderProbeResult {
  provider_id: string;
  availability_state: ProviderAvailabilityState;
  api_surface_version: string | null;
  error_category: ProviderErrorCategory | null;
  safe_message: string | null;
  probed_at: string;
}

export interface ProviderMessageInput {
  role: 'system' | 'user' | 'assistant';
  content: string;
  content_type?: 'text';
}

export interface ProviderGenerateRequestInput {
  model_id: string;
  messages: ProviderMessageInput[];
  system_instruction?: string | null;
  maximum_output_tokens?: number | null;
  temperature?: number | null;
  top_p?: number | null;
  top_k?: number | null;
  stop_sequences?: string[];
  response_format?: 'text' | 'json-object';
  seed?: number | null;
  explicit_user_confirmed: boolean;
  request_id?: string | null;
}

export interface NormalizedUsage {
  input_tokens: number | null;
  output_tokens: number | null;
  cached_input_tokens: number | null;
  total_tokens: number | null;
  provider_reported: boolean;
}

export interface ProviderGenerateResponse {
  provider_id: string;
  model_id: string;
  text: string;
  finish_reason: string;
  usage: NormalizedUsage;
  content_safety: {
    outcome: string;
    category: string | null;
    message: string | null;
    provider_request_id: string | null;
    retryable: boolean;
  };
  provider_request_id: string | null;
  duration_ms: number | null;
  compatibility_warnings: string[];
}

export interface ProviderUsageRecord {
  usage_id: string;
  provider_id: string;
  provider_model_id: string;
  request_id: string;
  input_tokens: number | null;
  output_tokens: number | null;
  cached_input_tokens: number | null;
  total_tokens: number | null;
  provider_reported: boolean;
  status: string;
  error_category: string | null;
  duration_ms: number | null;
  created_at: string;
}

export type ProviderBridgeResult<T> = T | { error: string };
