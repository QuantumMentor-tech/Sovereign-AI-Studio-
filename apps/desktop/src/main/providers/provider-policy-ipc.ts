/**
 * Typed IPC handlers for Phase 7 Step 43:
 * Provider Credential Security, Privacy, Cost, Usage, and Emergency Stop.
 */
import type { IpcMain } from 'electron';

import { PROVIDER_SECURITY_IPC_CHANNELS } from '../../shared/provider-security-ipc-channels.js';
import type { SaveProviderCredentialInput } from '../../shared/provider-credential-contracts.js';
import type { ConsentScope, PrivacyPolicyState } from '../../shared/provider-privacy-contracts.js';
import type { BudgetPolicyUpsertInput } from '../../shared/provider-budget-contracts.js';
import type { ProviderCredentialService } from '../security/provider-credential-service.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';
import { sanitizeVaultError } from '../security/provider-vault-redaction.js';

export interface BridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

async function fetchBackendJson<T>(
  getConfig: () => BackendConnectionConfig | null,
  path: string,
  init?: RequestInit
): Promise<BridgeResult<T>> {
  const cfg = getConfig();
  if (!cfg) {
    return { ok: false, error: 'Backend is not ready.' };
  }
  try {
    const res = await fetch(`http://127.0.0.1:${cfg.port}${path}`, {
      ...init,
      headers: {
        Authorization: `Bearer ${cfg.token}`,
        ...(init?.body ? { 'Content-Type': 'application/json' } : {}),
        ...(init?.headers ?? {}),
      },
    });
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      return { ok: false, error: text || `Request failed (${res.status})` };
    }
    const data = (await res.json()) as T;
    return { ok: true, data };
  } catch (err) {
    return { ok: false, error: sanitizeVaultError(err) };
  }
}

export function registerProviderSecurityIpc(
  ipcMain: IpcMain,
  credentialService: ProviderCredentialService,
  getConfig: () => BackendConnectionConfig | null
): void {
  ipcMain.handle(PROVIDER_SECURITY_IPC_CHANNELS.GET_STORAGE_STATUS, async () => {
    try {
      const data = await credentialService.getStorageStatus();
      return { ok: true, data };
    } catch (err) {
      return { ok: false, error: sanitizeVaultError(err) };
    }
  });

  ipcMain.handle(PROVIDER_SECURITY_IPC_CHANNELS.LIST_CREDENTIAL_METADATA, async () => {
    try {
      const items = await credentialService.listMetadata();
      return { ok: true, data: { items } };
    } catch (err) {
      return { ok: false, error: sanitizeVaultError(err) };
    }
  });

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.SAVE_CREDENTIAL,
    async (_evt, input: SaveProviderCredentialInput) => {
      try {
        const data = await credentialService.saveAndActivateCredential(input);
        return { ok: true, data };
      } catch (err) {
        return { ok: false, error: sanitizeVaultError(err) };
      }
    }
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.REVOKE_CREDENTIAL,
    async (_evt, providerId: string) => {
      try {
        const revoked = await credentialService.revokeCredential(providerId);
        return { ok: true, data: { revoked } };
      } catch (err) {
        return { ok: false, error: sanitizeVaultError(err) };
      }
    }
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.DELETE_CREDENTIAL,
    async (_evt, providerId: string) => {
      try {
        const deleted = await credentialService.deleteCredential(providerId);
        return { ok: true, data: { deleted } };
      } catch (err) {
        return { ok: false, error: sanitizeVaultError(err) };
      }
    }
  );

  ipcMain.handle(PROVIDER_SECURITY_IPC_CHANNELS.REHYDRATE_VAULT, async () => {
    try {
      const data = await credentialService.rehydrateAll();
      return { ok: true, data };
    } catch (err) {
      return { ok: false, error: sanitizeVaultError(err) };
    }
  });

  ipcMain.handle(PROVIDER_SECURITY_IPC_CHANNELS.GET_GATEWAY_STATE, async () =>
    fetchBackendJson(getConfig, '/api/v1/provider-security/state')
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.UPDATE_GATEWAY_STATE,
    async (
      _evt,
      body: {
        external_providers_enabled?: boolean;
        privacy_policy_state?: PrivacyPolicyState;
        max_concurrent_global?: number;
        max_concurrent_per_provider?: number;
        max_queued_requests?: number;
      }
    ) =>
      fetchBackendJson(getConfig, '/api/v1/provider-security/state', {
        method: 'PUT',
        body: JSON.stringify(body),
      })
  );

  ipcMain.handle(PROVIDER_SECURITY_IPC_CHANNELS.EMERGENCY_STOP, async () =>
    fetchBackendJson(getConfig, '/api/v1/provider-security/emergency-stop', {
      method: 'POST',
    })
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.LIST_CONSENTS,
    async (_evt, providerId?: string) => {
      const qs = providerId ? `?provider_id=${encodeURIComponent(providerId)}` : '';
      return fetchBackendJson(getConfig, `/api/v1/provider-security/consents${qs}`);
    }
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.GRANT_CONSENT,
    async (
      _evt,
      body: {
        provider_id: string;
        scope: ConsentScope;
        session_id?: string | null;
        data_categories?: string[];
      }
    ) =>
      fetchBackendJson(getConfig, '/api/v1/provider-security/consents', {
        method: 'POST',
        body: JSON.stringify(body),
      })
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.REVOKE_CONSENT,
    async (_evt, consentId: string) =>
      fetchBackendJson(
        getConfig,
        `/api/v1/provider-security/consents/${encodeURIComponent(consentId)}`,
        { method: 'DELETE' }
      )
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.PREVIEW_OUTBOUND,
    async (_evt, body: Record<string, unknown>) =>
      fetchBackendJson(getConfig, '/api/v1/provider-security/outbound-preview', {
        method: 'POST',
        body: JSON.stringify(body),
      })
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.LIST_USAGE_EVENTS,
    async (_evt, providerId?: string, limit?: number) => {
      const params = new URLSearchParams();
      if (providerId) params.set('provider_id', providerId);
      if (typeof limit === 'number') params.set('limit', String(limit));
      const qs = params.toString() ? `?${params.toString()}` : '';
      return fetchBackendJson(getConfig, `/api/v1/provider-security/usage${qs}`);
    }
  );

  ipcMain.handle(PROVIDER_SECURITY_IPC_CHANNELS.GET_USAGE_SUMMARY, async () =>
    fetchBackendJson(getConfig, '/api/v1/provider-security/usage/summary')
  );

  ipcMain.handle(PROVIDER_SECURITY_IPC_CHANNELS.LIST_PRICING_PROFILES, async () =>
    fetchBackendJson(getConfig, '/api/v1/provider-security/pricing')
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.UPSERT_PRICING_PROFILE,
    async (_evt, body: Record<string, unknown>) =>
      fetchBackendJson(getConfig, '/api/v1/provider-security/pricing', {
        method: 'POST',
        body: JSON.stringify(body),
      })
  );

  ipcMain.handle(PROVIDER_SECURITY_IPC_CHANNELS.LIST_BUDGET_POLICIES, async () =>
    fetchBackendJson(getConfig, '/api/v1/provider-security/budgets')
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.UPSERT_BUDGET_POLICY,
    async (_evt, body: BudgetPolicyUpsertInput) =>
      fetchBackendJson(getConfig, '/api/v1/provider-security/budgets', {
        method: 'POST',
        body: JSON.stringify(body),
      })
  );

  ipcMain.handle(
    PROVIDER_SECURITY_IPC_CHANNELS.LIST_AUDIT_EVENTS,
    async (_evt, limit?: number) => {
      const qs = typeof limit === 'number' ? `?limit=${limit}` : '';
      return fetchBackendJson(getConfig, `/api/v1/provider-security/audit${qs}`);
    }
  );
}
