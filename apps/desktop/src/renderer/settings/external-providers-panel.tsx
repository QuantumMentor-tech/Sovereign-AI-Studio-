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
import type { CompatibleProviderRecord } from '../../shared/compatible-provider-contracts.js';
import { ProviderSecurityPanel } from './provider-security-panel.js';

export function ExternalProvidersPanel(): ReactElement {
  const [providers, setProviders] = useState<ProviderRecord[]>([]);
  const [compatibleProviders, setCompatibleProviders] = useState<CompatibleProviderRecord[]>([]);
  const [modelsByProvider, setModelsByProvider] = useState<Record<string, NormalizedProviderModel[]>>({});
  const [credentialInputs, setCredentialInputs] = useState<Record<string, string>>({});
  const [compatName, setCompatName] = useState<string>('');
  const [compatBaseUrl, setCompatBaseUrl] = useState<string>('');
  const [statusNotice, setStatusNotice] = useState<string>('');
  const [errorNotice, setErrorNotice] = useState<string | null>(null);

  const loadProviders = useCallback(async () => {
    const res = await window.sovereign?.providers?.list();
    if (res && !('error' in res)) {
      setProviders(res.providers);
    }
    const compatRes = await window.sovereign?.compatibleProviders?.list(true);
    if (compatRes && !('error' in compatRes)) {
      setCompatibleProviders(compatRes.compatible_providers);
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

                  {p.provider_id === 'deepseek' && (
                    <div style={{ fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
                      Thinking mode: Disabled, Provider default, or Enabled | Reasoning used: Yes or No | Reasoning-token usage: provider reported or unavailable (raw reasoning text is never displayed or stored).
                    </div>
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

      <Card variant="outlined" padding="md">
        <Card.Header>
          <h4 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)' }}>Compatible Providers</h4>
        </Card.Header>
        <Card.Body>
          <Stack gap={3}>
            <p style={{ margin: 0, fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
              Compatible providers require external HTTPS origins, TLS verification, Bearer-only auth, fixed /v1 paths, and explicit model allowlists. Private networks, localhost, and redirects are blocked.
            </p>
            <div style={{ display: 'flex', gap: 'var(--sov-space-2)', flexWrap: 'wrap', alignItems: 'flex-end' }}>
              <label style={{ display: 'flex', flexDirection: 'column', gap: 4, fontSize: 'var(--sov-font-size-200)' }}>
                <span>Display Name</span>
                <input
                  type="text"
                  aria-label="Compatible provider display name"
                  value={compatName}
                  onChange={(e) => setCompatName(e.target.value)}
                  placeholder="My Compatible Provider"
                />
              </label>
              <label style={{ display: 'flex', flexDirection: 'column', gap: 4, fontSize: 'var(--sov-font-size-200)' }}>
                <span>HTTPS Base URL</span>
                <input
                  type="url"
                  aria-label="Compatible provider HTTPS base URL"
                  value={compatBaseUrl}
                  onChange={(e) => setCompatBaseUrl(e.target.value)}
                  placeholder="https://provider.example.com"
                />
              </label>
              <Button
                variant="secondary"
                size="sm"
                onClick={() => {
                  void (async () => {
                    setErrorNotice(null);
                    const res = await window.sovereign?.compatibleProviders?.create({
                      display_name: compatName,
                      base_url: compatBaseUrl,
                    });
                    if (!res || 'error' in res) {
                      setErrorNotice(res && 'error' in res ? res.error : 'Unable to add compatible provider.');
                      return;
                    }
                    setCompatName('');
                    setCompatBaseUrl('');
                    setStatusNotice(`Added compatible provider ${res.compatible_provider.display_name}.`);
                    void loadProviders();
                  })();
                }}
              >
                Add Compatible Provider
              </Button>
            </div>

            {compatibleProviders.map((cp) => (
              <div key={cp.compatible_provider_id} style={{ padding: '8px 0', borderTop: '1px solid var(--sov-color-border-subtle, #333)' }}>
                <div style={{ fontSize: 'var(--sov-font-size-200)' }}>
                  <strong>{cp.display_name}</strong> ({cp.hostname}) | {cp.status} | {cp.enabled ? 'Enabled' : 'Disabled'} | {cp.availability_state}
                </div>
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginTop: 6 }}>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => {
                      void (async () => {
                        if (cp.status === 'archived') {
                          await window.sovereign?.compatibleProviders?.restore(cp.compatible_provider_id);
                        } else {
                          await window.sovereign?.compatibleProviders?.archive(cp.compatible_provider_id);
                        }
                        void loadProviders();
                      })();
                    }}
                  >
                    {cp.status === 'archived' ? 'Restore' : 'Archive'}
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => {
                      void (async () => {
                        await window.sovereign?.compatibleProviders?.test(cp.compatible_provider_id);
                        void loadProviders();
                      })();
                    }}
                  >
                    Test Connection
                  </Button>
                </div>
              </div>
            ))}
          </Stack>
        </Card.Body>
      </Card>

      <ProviderSecurityPanel />
    </Stack>
  );
}
