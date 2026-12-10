/**
 * Shared provider usage & pricing contracts (Step 43).
 */

export type CostConfidence = 'provider-reported' | 'calculated' | 'estimated' | 'unknown';

export type UsageEventStatus =
  | 'completed'
  | 'failed'
  | 'cancelled'
  | 'timed-out'
  | 'blocked-by-policy';

export interface UsageEventRecord {
  usage_event_id: string;
  provider_id: string;
  provider_model_id: string;
  request_kind: string;
  session_id: string | null;
  request_started_at: string;
  request_completed_at: string | null;
  status: UsageEventStatus;
  input_tokens: number | null;
  output_tokens: number | null;
  cached_input_tokens: number | null;
  reasoning_tokens: number | null;
  total_tokens: number | null;
  provider_reported: boolean;
  estimated_cost_minor_units: number | null;
  currency: string | null;
  pricing_profile_id: string | null;
  cost_confidence: CostConfidence;
  failure_code: string | null;
}

export interface UsageSummary {
  total_requests: number;
  total_input_tokens: number;
  total_output_tokens: number;
  total_tokens: number;
  total_estimated_cost_minor_units: number;
  daily_estimated_cost_minor_units: number;
  monthly_estimated_cost_minor_units: number;
  currency: string;
  disclaimer: string;
}

export interface PricingProfileRecord {
  pricing_profile_id: string;
  provider_id: string;
  provider_model_pattern: string;
  currency: string;
  input_cost_per_million_tokens: number;
  output_cost_per_million_tokens: number;
  cached_input_cost_per_million_tokens: number | null;
  reasoning_cost_per_million_tokens: number | null;
  effective_from: string;
  effective_until: string | null;
  source_label: string;
  status: 'active' | 'archived';
  revision: number;
  created_at: string;
  updated_at: string;
}
