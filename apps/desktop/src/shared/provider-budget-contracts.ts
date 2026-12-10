/**
 * Shared provider budget policy contracts (Step 43).
 */

export type BudgetScope = 'global' | 'provider' | 'model' | 'daily' | 'monthly' | 'per-request';

export type UnknownCostPolicy = 'block' | 'confirm' | 'allow-with-warning';

export interface BudgetPolicyRecord {
  budget_policy_id: string;
  scope: BudgetScope;
  provider_id: string | null;
  provider_model_pattern: string | null;
  currency: string;
  soft_limit_minor_units: number | null;
  hard_limit_minor_units: number | null;
  warning_threshold_percent: number;
  reset_time_zone: string;
  unknown_cost_policy: UnknownCostPolicy;
  enabled: boolean;
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface BudgetPolicyUpsertInput {
  budget_policy_id?: string;
  scope: BudgetScope;
  provider_id?: string | null;
  provider_model_pattern?: string | null;
  currency?: string;
  soft_limit_minor_units?: number | null;
  hard_limit_minor_units?: number | null;
  warning_threshold_percent?: number;
  reset_time_zone?: string;
  unknown_cost_policy?: UnknownCostPolicy;
  enabled?: boolean;
}
