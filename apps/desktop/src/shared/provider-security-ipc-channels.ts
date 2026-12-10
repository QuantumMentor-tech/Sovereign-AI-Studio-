/**
 * Typed IPC channel constants for Phase 7 Step 43:
 * Provider Credential Security, Privacy, Cost, Usage, and Emergency Stop.
 */

export const PROVIDER_SECURITY_IPC_CHANNELS = {
  GET_STORAGE_STATUS: 'sovereign:providerSecurity:getStorageStatus',
  LIST_CREDENTIAL_METADATA: 'sovereign:providerSecurity:listCredentialMetadata',
  SAVE_CREDENTIAL: 'sovereign:providerSecurity:saveCredential',
  REVOKE_CREDENTIAL: 'sovereign:providerSecurity:revokeCredential',
  DELETE_CREDENTIAL: 'sovereign:providerSecurity:deleteCredential',
  REHYDRATE_VAULT: 'sovereign:providerSecurity:rehydrateVault',
  GET_GATEWAY_STATE: 'sovereign:providerSecurity:getGatewayState',
  UPDATE_GATEWAY_STATE: 'sovereign:providerSecurity:updateGatewayState',
  EMERGENCY_STOP: 'sovereign:providerSecurity:emergencyStop',
  LIST_CONSENTS: 'sovereign:providerSecurity:listConsents',
  GRANT_CONSENT: 'sovereign:providerSecurity:grantConsent',
  REVOKE_CONSENT: 'sovereign:providerSecurity:revokeConsent',
  PREVIEW_OUTBOUND: 'sovereign:providerSecurity:previewOutbound',
  LIST_USAGE_EVENTS: 'sovereign:providerSecurity:listUsageEvents',
  GET_USAGE_SUMMARY: 'sovereign:providerSecurity:getUsageSummary',
  LIST_PRICING_PROFILES: 'sovereign:providerSecurity:listPricingProfiles',
  UPSERT_PRICING_PROFILE: 'sovereign:providerSecurity:upsertPricingProfile',
  LIST_BUDGET_POLICIES: 'sovereign:providerSecurity:listBudgetPolicies',
  UPSERT_BUDGET_POLICY: 'sovereign:providerSecurity:upsertBudgetPolicy',
  LIST_AUDIT_EVENTS: 'sovereign:providerSecurity:listAuditEvents',
} as const;
