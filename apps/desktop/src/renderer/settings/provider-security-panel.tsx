import React, { useCallback, useEffect, useState } from 'react';
import { Button, Card, Stack } from '@sovereign/design-system';
import type {
  ProviderCredentialMetadata,
  SecureStorageStatus,
} from '../../shared/provider-credential-contracts.js';
import type {
  ExternalGatewayState,
  PolicyAuditEventRecord,
  PrivacyConsentRecord,
  PrivacyPolicyState,
} from '../../shared/provider-privacy-contracts.js';
import type { UsageSummary } from '../../shared/provider-usage-contracts.js';
import type { BudgetPolicyRecord } from '../../shared/provider-budget-contracts.js';

export function ProviderSecurityPanel(): React.JSX.Element {
  const [storageStatus, setStorageStatus] = useState<SecureStorageStatus | null>(null);
  const [gatewayState, setGatewayState] = useState<ExternalGatewayState | null>(null);
  const [credentials, setCredentials] = useState<ProviderCredentialMetadata[]>([]);
  const [consents, setConsents] = useState<PrivacyConsentRecord[]>([]);
  const [usageSummary, setUsageSummary] = useState<UsageSummary | null>(null);
  const [budgets, setBudgets] = useState<BudgetPolicyRecord[]>([]);
  const [auditEvents, setAuditEvents] = useState<PolicyAuditEventRecord[]>([]);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const [credProviderId, setCredProviderId] = useState('openai');
  const [credLabel, setCredLabel] = useState('');
  const [credSecret, setCredSecret] = useState('');

  const [budgetHardLimit, setBudgetHardLimit] = useState('1000');

  const refreshAll = useCallback(async () => {
    const api = window.sovereign?.providerSecurity;
    if (!api) return;
    const [st, gw, creds, cons, usg, bdg, aud] = await Promise.all([
      api.getStorageStatus(),
      api.getGatewayState(),
      api.listCredentialMetadata(),
      api.listConsents(),
      api.getUsageSummary(),
      api.listBudgetPolicies(),
      api.listAuditEvents(20),
    ]);
    if (st.ok && st.data) setStorageStatus(st.data);
    if (gw.ok && gw.data) setGatewayState(gw.data.state);
    if (creds.ok && creds.data) setCredentials(creds.data.items);
    if (cons.ok && cons.data) setConsents(cons.data.items);
    if (usg.ok && usg.data) setUsageSummary(usg.data.summary);
    if (bdg.ok && bdg.data) setBudgets(bdg.data.items);
    if (aud.ok && aud.data) setAuditEvents(aud.data.items);
  }, []);

  useEffect(() => {
    void refreshAll();
  }, [refreshAll]);

  const handleEmergencyStop = async () => {
    const api = window.sovereign?.providerSecurity;
    if (!api) return;
    const res = await api.emergencyStop();
    if (res.ok && res.data) {
      setGatewayState(res.data.state);
      setStatusMessage(
        `Emergency Stop activated: cleared ${res.data.cleared_leases} active credential lease(s).`
      );
      void refreshAll();
    } else if (res.error) {
      setStatusMessage(res.error);
    }
  };

  const handleToggleGlobalExternal = async () => {
    const api = window.sovereign?.providerSecurity;
    if (!api || !gatewayState) return;
    const res = await api.updateGatewayState({
      external_providers_enabled: !gatewayState.external_providers_enabled,
    });
    if (res.ok && res.data) {
      setGatewayState(res.data.state);
      void refreshAll();
    }
  };

  const handlePrivacyPolicyChange = async (nextPolicy: PrivacyPolicyState) => {
    const api = window.sovereign?.providerSecurity;
    if (!api) return;
    const res = await api.updateGatewayState({ privacy_policy_state: nextPolicy });
    if (res.ok && res.data) {
      setGatewayState(res.data.state);
    }
  };

  const handleSaveCredential = async () => {
    const api = window.sovereign?.providerSecurity;
    if (!api || !credSecret.trim()) return;
    const res = await api.saveCredential({
      providerId: credProviderId,
      displayLabel: credLabel.trim() || `${credProviderId} key`,
      secretValue: credSecret,
    });
    setCredSecret('');
    if (res.ok && res.data) {
      setStatusMessage(
        res.data.warningMessage ??
          `Credential saved (${res.data.storageMode}). Never displayed again.`
      );
      void refreshAll();
    } else {
      setStatusMessage(res.error ?? 'Failed to save credential.');
    }
  };

  const handleAddDailyBudget = async () => {
    const api = window.sovereign?.providerSecurity;
    if (!api) return;
    const hardVal = Number.parseInt(budgetHardLimit, 10);
    if (Number.isNaN(hardVal) || hardVal < 0) return;
    const res = await api.upsertBudgetPolicy({
      scope: 'daily',
      currency: 'USD',
      hard_limit_minor_units: hardVal,
      soft_limit_minor_units: Math.floor(hardVal * 0.8),
      unknown_cost_policy: 'confirm',
    });
    if (res.ok) {
      setStatusMessage('Daily budget policy saved.');
      void refreshAll();
    }
  };

  return (
    <Stack gap={4}>
      <Card variant="outlined">
        <Card.Header>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%', gap: 12, flexWrap: 'wrap' }}>
            <div>
              <h3 style={{ margin: 0 }}>External Provider Security</h3>
              <p style={{ margin: '4px 0 0', fontSize: 'var(--sov-font-size-200)' }}>
                Local-first protection: OS-backed vault, explicit outbound consent, usage ledger, and Emergency Stop.
              </p>
            </div>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
              <span style={{ padding: '2px 8px', borderRadius: 4, border: '1px solid var(--sov-color-border-subtle, #555)', fontSize: 'var(--sov-font-size-200)' }}>
                {gatewayState?.external_providers_enabled ? 'External Enabled' : 'External Disabled'}
              </span>
              {gatewayState?.emergency_stopped && (
                <span style={{ padding: '2px 8px', borderRadius: 4, border: '1px solid var(--sov-color-danger, #c62828)', fontSize: 'var(--sov-font-size-200)' }}>
                  Emergency Stopped
                </span>
              )}
              <Button variant="secondary" size="sm" onClick={() => { void handleToggleGlobalExternal(); }}>
                {gatewayState?.external_providers_enabled ? 'Disable External AI' : 'Enable External AI'}
              </Button>
              <Button variant="danger" size="sm" onClick={() => { void handleEmergencyStop(); }}>
                Stop All External AI Activity
              </Button>
            </div>
          </div>
        </Card.Header>
        <Card.Body>
          <Stack gap={3}>
            {statusMessage && (
              <div role="status" style={{ fontSize: 'var(--sov-font-size-200)', padding: 8, border: '1px solid var(--sov-color-border-subtle, #444)' }}>
                {statusMessage}
              </div>
            )}
            {storageStatus && (
              <div style={{ fontSize: 'var(--sov-font-size-200)' }}>
                <strong>Secure Storage:</strong> {storageStatus.selectedBackend} ({storageStatus.fallbackMode})
                {storageStatus.warningMessage ? ` — ${storageStatus.warningMessage}` : ''}
              </div>
            )}
          </Stack>
        </Card.Body>
      </Card>

      <Card variant="outlined">
        <Card.Header>
          <h3 style={{ margin: 0 }}>API Credentials</h3>
        </Card.Header>
        <Card.Body>
          <Stack gap={2}>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center' }}>
              <label htmlFor="sec-cred-provider">Provider</label>
              <select
                id="sec-cred-provider"
                value={credProviderId}
                onChange={(e) => setCredProviderId(e.target.value)}
              >
                <option value="openai">OpenAI</option>
                <option value="anthropic">Anthropic</option>
                <option value="google-gemini">Google Gemini</option>
                <option value="deepseek">DeepSeek</option>
              </select>
              <input
                type="text"
                aria-label="Credential Label"
                placeholder="Label (optional)"
                value={credLabel}
                onChange={(e) => setCredLabel(e.target.value)}
              />
              <input
                type="password"
                aria-label="API Key Secret"
                placeholder="Paste API key (never displayed again)"
                value={credSecret}
                onChange={(e) => setCredSecret(e.target.value)}
              />
              <Button variant="primary" size="sm" onClick={() => { void handleSaveCredential(); }}>
                Save & Activate
              </Button>
            </div>
            {credentials.map((c) => (
              <div key={c.credential_id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: 'var(--sov-font-size-200)', padding: '6px 0', borderTop: '1px solid var(--sov-color-border-subtle, #333)' }}>
                <span>
                  <strong>{c.provider_id}</strong> — {c.display_label} | {c.storage_mode} | {c.credential_state}
                </span>
                <div style={{ display: 'flex', gap: 6 }}>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => {
                      void (async () => {
                        await window.sovereign?.providerSecurity?.revokeCredential(c.provider_id);
                        void refreshAll();
                      })();
                    }}
                  >
                    Revoke
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => {
                      void (async () => {
                        await window.sovereign?.providerSecurity?.deleteCredential(c.provider_id);
                        void refreshAll();
                      })();
                    }}
                  >
                    Delete
                  </Button>
                </div>
              </div>
            ))}
          </Stack>
        </Card.Body>
      </Card>

      <Card variant="outlined">
        <Card.Header>
          <h3 style={{ margin: 0 }}>Privacy and Data Sharing</h3>
        </Card.Header>
        <Card.Body>
          <Stack gap={2}>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
              <label htmlFor="privacy-policy-select">Outbound Policy:</label>
              <select
                id="privacy-policy-select"
                value={gatewayState?.privacy_policy_state ?? 'ask-before-external'}
                onChange={(e) => { void handlePrivacyPolicyChange(e.target.value as PrivacyPolicyState); }}
              >
                <option value="local-only">Local Only</option>
                <option value="ask-before-external">Ask Before External</option>
                <option value="external-allowed">External Allowed</option>
                <option value="external-blocked">External Blocked</option>
              </select>
            </div>
            <div style={{ fontSize: 'var(--sov-font-size-200)' }}>
              Active Consents: {consents.length}
            </div>
            {consents.map((con) => (
              <div key={con.consent_id} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 'var(--sov-font-size-200)' }}>
                <span>{con.provider_id} ({con.scope})</span>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => {
                    void (async () => {
                      await window.sovereign?.providerSecurity?.revokeConsent(con.consent_id);
                      void refreshAll();
                    })();
                  }}
                >
                  Revoke Consent
                </Button>
              </div>
            ))}
          </Stack>
        </Card.Body>
      </Card>

      <Card variant="outlined">
        <Card.Header>
          <h3 style={{ margin: 0 }}>Cost and Usage</h3>
        </Card.Header>
        <Card.Body>
          {usageSummary ? (
            <div style={{ fontSize: 'var(--sov-font-size-200)' }}>
              Requests: {usageSummary.total_requests} | Tokens: {usageSummary.total_tokens} | Daily Est.: {usageSummary.daily_estimated_cost_minor_units} {usageSummary.currency} minor units | Monthly Est.: {usageSummary.monthly_estimated_cost_minor_units} {usageSummary.currency} minor units
              <div style={{ opacity: 0.8, marginTop: 4 }}>{usageSummary.disclaimer}</div>
            </div>
          ) : (
            <div style={{ fontSize: 'var(--sov-font-size-200)' }}>No usage recorded yet.</div>
          )}
        </Card.Body>
      </Card>

      <Card variant="outlined">
        <Card.Header>
          <h3 style={{ margin: 0 }}>Budgets</h3>
        </Card.Header>
        <Card.Body>
          <Stack gap={2}>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
              <label htmlFor="daily-budget-limit">Daily Hard Limit (minor units):</label>
              <input
                id="daily-budget-limit"
                type="number"
                value={budgetHardLimit}
                onChange={(e) => setBudgetHardLimit(e.target.value)}
              />
              <Button variant="secondary" size="sm" onClick={() => { void handleAddDailyBudget(); }}>
                Save Daily Budget
              </Button>
            </div>
            {budgets.map((b) => (
              <div key={b.budget_policy_id} style={{ fontSize: 'var(--sov-font-size-200)' }}>
                {b.scope} | Soft: {b.soft_limit_minor_units ?? 'none'} | Hard: {b.hard_limit_minor_units ?? 'none'} {b.currency} | Unknown Cost: {b.unknown_cost_policy}
              </div>
            ))}
          </Stack>
        </Card.Body>
      </Card>

      <Card variant="outlined">
        <Card.Header>
          <h3 style={{ margin: 0 }}>Provider Audit</h3>
        </Card.Header>
        <Card.Body>
          {auditEvents.length === 0 ? (
            <div style={{ fontSize: 'var(--sov-font-size-200)' }}>No policy audit events recorded.</div>
          ) : (
            auditEvents.map((a) => (
              <div key={a.audit_id} style={{ fontSize: 'var(--sov-font-size-200)', padding: '2px 0' }}>
                {a.created_at} — {a.event_type} {a.provider_id ? `(${a.provider_id})` : ''} {a.detail_code ?? ''}
              </div>
            ))
          )}
        </Card.Body>
      </Card>
    </Stack>
  );
}
