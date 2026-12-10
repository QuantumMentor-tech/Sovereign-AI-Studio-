/**
 * External Providers settings panel — Step 38.
 * Manages explicit provider enablement, session-only credentials (never displayed after submit),
 * connection probing, model catalog refresh, and external-data privacy notices.
 */
import { useCallback, useEffect, useState, type ReactElement } from 'react';
import { Card, Stack, Button } from '@sovereign/design-system';
import type {
  NormalizedProviderModel,
  ProviderRecord,
} from '../../shared/provider-contracts.js';

export function ExternalProvidersPanel(): ReactElement {
  const [providers, setProviders] = useState<ProviderRecord[]>([]);
  const [modelsByProvider, setModelsByProvider] = useState<Record<string, NormalizedProviderModel[]>>({});
  const [credentialInputs, setCredentialInputs] = useState<Record<string, string>>({});
  const [statusNotice, setStatusNotice] = useState<string>('');
  const [errorNotice, setErrorNotice] = useState<string | null>(null);

  const loadProviders = useCallback(async () => {
    const res = await window.sovereign?.providers?.list();
    if (res && !('error' in res)) {
      setProviders(res.providers);
    }
  }, []);

  useEffect(() => {
    void loadProviders();
  }, [loadProviders]);

  const handleToggleEnabled = async (provider: ProviderRecord) => {
    setErrorNotice(null);
    const res = await window.sovereign?.providers?.setEnabled(provider.provider_id, !provider.enabled);
    if (!res || 'error' in res) {
      setErrorNotice(res && 'error' in res ? res.error : 'Unable to update provider.');
      return;
    }
    setStatusNotice(`${provider.display_name} ${res.provider.enabled ? 'enabled' : 'disabled'}.`);
    void loadProviders();
  };

  const handleSaveCredential = async (provider: ProviderRecord) => {
    setErrorNotice(null);
    const raw = credentialInputs[provider.provider_id] ?? '';
    const res = await window.sovereign?.providers?.setCredential(provider.provider_id, raw || null);
    setCredentialInputs((prev) => ({ ...prev, [provider.provider_id]: '' }));
    if (!res || 'error' in res) {
      setErrorNotice(res && 'error' in res ? res.error : 'Unable to update session credential.');
      return;
    }
    setStatusNotice(
      res.provider.credential_configured
        ? `Session credential set for ${provider.display_name} (not stored on disk).`
        : `Session credential cleared for ${provider.display_name}.`,
    );
    void loadProviders();
  };

  const handleProbe = async (provider: ProviderRecord) => {
    setErrorNotice(null);
    const res = await window.sovereign?.providers?.probe(provider.provider_id);
    if (!res || 'error' in res) {
      setErrorNotice(res && 'error' in res ? res.error : 'Connection test failed.');
      return;
    }
    setStatusNotice(`${provider.display_name} probe status: ${res.probe.availability_state}.`);
    void loadProviders();
  };

  const handleRefreshModels = async (provider: ProviderRecord) => {
    setErrorNotice(null);
    const res = await window.sovereign?.providers?.refreshModels(provider.provider_id);
    if (!res || 'error' in res) {
      setErrorNotice(res && 'error' in res ? res.error : 'Unable to refresh models.');
      return;
    }
    setModelsByProvider((prev) => ({ ...prev, [provider.provider_id]: res.models }));
    setStatusNotice(`Discovered ${res.models.length} models for ${provider.display_name}.`);
  };

  return (
    <Stack gap={4}>
      <Card variant="outlined" padding="md">
        <Card.Header>
          <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-400)' }}>
            External Providers
          </h3>
        </Card.Header>
        <Card.Body>
          <Stack gap={3}>
            <p style={{ margin: 0, fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
              External LLM providers are disabled by default and are never invoked automatically.
              Session credentials remain in backend memory only and are cleared on exit.
            </p>
            <div role="status" aria-live="polite" style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
              {statusNotice}
            </div>
            {errorNotice && (
              <div role="alert" style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-danger, #c62828)' }}>
                {errorNotice}
              </div>
            )}
          </Stack>
        </Card.Body>
      </Card>

      {providers.length === 0 ? (
        <Card variant="outlined" padding="md">
          <Card.Body>
            <p style={{ margin: 0, fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
              Unified provider gateway is ready. No external provider adapters are registered yet.
            </p>
          </Card.Body>
        </Card>
      ) : (
        providers.map((p) => {
          const models = modelsByProvider[p.provider_id] ?? [];
          return (
            <Card key={p.provider_id} variant="outlined" padding="md">
              <Card.Header>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
                  <strong>{p.display_name}</strong>
                  <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
                    {p.enabled ? 'Enabled' : 'Disabled'} | {p.availability_state}
                  </span>
                </div>
              </Card.Header>
              <Card.Body>
                <Stack gap={3}>
                  <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
                    Credential: {p.credential_configured ? 'Configured (session-only)' : 'Not configured'}
                    {p.api_surface_version ? ` | API Surface: ${p.api_surface_version}` : ''}
                    {p.last_probe_at ? ` | Last probe: ${p.last_probe_at}` : ''}
                    {p.last_probe_error_code ? ` | Error: ${p.last_probe_error_code}` : ''}
                  </div>

                  <div style={{ display: 'flex', gap: 'var(--sov-space-2)', flexWrap: 'wrap', alignItems: 'flex-end' }}>
                    <label style={{ display: 'flex', flexDirection: 'column', gap: 4, fontSize: 'var(--sov-font-size-200)' }}>
                      <span>Session Credential</span>
                      <input
                        type="password"
                        autoComplete="off"
                        aria-label={`${p.display_name} session credential`}
                        value={credentialInputs[p.provider_id] ?? ''}
                        onChange={(e) =>
                          setCredentialInputs((prev) => ({ ...prev, [p.provider_id]: e.target.value }))
                        }
                        placeholder="Enter session API key"
                      />
                    </label>
                    <Button variant="secondary" size="sm" onClick={() => { void handleSaveCredential(p); }}>
                      Save Session Key
                    </Button>
                    <Button variant="ghost" size="sm" onClick={() => { void handleToggleEnabled(p); }}>
                      {p.enabled ? 'Disable' : 'Enable'}
                    </Button>
                    <Button variant="ghost" size="sm" onClick={() => { void handleProbe(p); }}>
                      Test Connection
                    </Button>
                    <Button variant="ghost" size="sm" onClick={() => { void handleRefreshModels(p); }}>
                      Refresh Models
                    </Button>
                  </div>

                  {p.provider_id === 'google-gemini' && (
                    <p style={{ margin: 0, fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
                      This request will send the selected prompt and context to Google Gemini. Local file paths, credentials, hidden application metadata, and unrelated session data are not included.
                    </p>
                  )}

                  {models.length > 0 && (
                    <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
                      Models ({models.length}, {models[0]?.status === 'stale' ? 'stale' : 'active'}): {models.slice(0, 5).map((m) => m.provider_model_id).join(', ')}
                    </div>
                  )}
                </Stack>
              </Card.Body>
            </Card>
          );
        })
      )}
    </Stack>
  );
}
