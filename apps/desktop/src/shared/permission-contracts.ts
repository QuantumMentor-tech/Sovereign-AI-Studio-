/**
 * Shared Permission & Resource Scope contracts (Phase 8 Step 48).
 */

export type ResourceKind =
  | 'project'
  | 'workspace'
  | 'session'
  | 'model'
  | 'model-profile'
  | 'provider'
  | 'provider-model'
  | 'registry-record'
  | 'plan'
  | 'plan-step'
  | 'generated-output'
  | 'future-artifact';

export interface ResourceScope {
  resource_kind: ResourceKind;
  resource_id: string;
  ownership_constraint: string;
  access_boundary: string;
}

export interface AuthorizationPolicyVersions {
  policy_version_id: string;
  permission_registry_version: string;
  approval_policy_version: string;
  risk_policy_version: string;
  provider_policy_version: string;
}
