/**
 * Runtime Adapters and Smoke Test panel — Step 33.
 * No executable paths. No command flags. Fixed smoke-test prompt.
 * Accessible. No native confirm(). No general prompt editor.
 */
import type { ReactElement } from 'react';
import { useState, useEffect, useCallback } from 'react';
import type { AdapterInfo, RuntimeStatus } from '../../shared/runtime-contracts.js';

// Fixed smoke-test prompt — never user-controlled
const SMOKE_TEST_PROMPT = 'Return the single word READY.';
const SMOKE_TEST_MAX_TOKENS = 10;

function _AdapterRow({ adapter }: { adapter: AdapterInfo }): ReactElement {
  const stateColors: Record<string, string> = {
    supported: 'var(--sov-color-feedback-success)',
    'not-installed': 'var(--sov-color-feedback-warning)',
    incompatible: 'var(--sov-color-feedback-error)',
    unknown: 'var(--sov-color-text-secondary)',
  };
  const color = stateColors[adapter.availability_state] || stateColors.unknown;
  return (
    <li
      style={{ padding: 'var(--sov-space-2) 0', borderBottom: '1px solid var(--sov-color-border-subtle)' }}
      aria-label={`${adapter.display_name}: ${adapter.availability_state}`}
    >
      <span style={{ fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}>
        {adapter.display_name}
      </span>
      <span
        aria-live="polite"
        style={{ marginLeft: 'var(--sov-space-3)', fontSize: 'var(--sov-font-size-100)', color }}
      >
        {adapter.availability_state}
        {adapter.runtime_version ? ` (${adapter.runtime_version})` : ''}
      </span>
      {adapter.availability_state === 'not-installed' && (
        <p style={{ fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-secondary)', margin: '4px 0 0' }}>
          Install {adapter.display_name} locally to enable this runtime.
        </p>
      )}
    </li>
  );
}

interface RuntimePanelProps {
  readonly modelId?: string | null;
}

export function RuntimePanel({ modelId }: RuntimePanelProps): ReactElement {
  const [adapters, setAdapters] = useState<AdapterInfo[]>([]);
  const [status, setStatus] = useState<RuntimeStatus | null>(null);
  const [probing, setProbing] = useState(false);
  const [smokeResult, setSmokeResult] = useState<string | null>(null);
  const [smokeRunning, setSmokeRunning] = useState(false);
  const [warnings, setWarnings] = useState<string[]>([]);

  const loadAdapters = useCallback(async () => {
    try {
      const result = await window.sovereign?.runtime?.listAdapters?.();
      if (Array.isArray(result)) {
        setAdapters(result as AdapterInfo[]);
      }
    } catch { /* non-fatal */ }
  }, []);

  const loadStatus = useCallback(async () => {
    try {
      const result = await window.sovereign?.runtime?.getStatus?.();
      if (result && typeof result === 'object' && 'state' in result) {
        setStatus(result as RuntimeStatus);
      }
    } catch { /* non-fatal */ }
  }, []);

  useEffect(() => {
    loadAdapters();
    loadStatus();
  }, [loadAdapters, loadStatus]);

  const handleProbe = async () => {
    setProbing(true);
    try {
      await window.sovereign?.runtime?.probeAdapters?.();
      await loadAdapters();
      await loadStatus();
    } finally {
      setProbing(false);
    }
  };

  const handleSmokeTest = async () => {
    if (!modelId) return;
    // Adapter auto-selection: prefer supported adapter
    const supportedAdapter = adapters.find(a => a.availability_state === 'supported');
    if (!supportedAdapter) {
      setSmokeResult('No supported runtime adapter available.');
      return;
    }
    setSmokeRunning(true);
    setSmokeResult(null);
    try {
      const result = await window.sovereign?.runtime?.generateOnce?.({
        model_id: modelId,
        adapter_id: supportedAdapter.adapter_id,
        prompt: SMOKE_TEST_PROMPT,
        maximum_new_tokens: SMOKE_TEST_MAX_TOKENS,
        temperature: 0.0,
      });
      if (result && typeof result === 'object' && 'text' in result) {
        const r = result as { text: string; finish_reason: string; runtime_warnings?: string[] };
        setSmokeResult(`Result: "${r.text}" (${r.finish_reason})`);
        setWarnings(r.runtime_warnings ?? []);
      }
    } catch (e) {
      setSmokeResult('Smoke test failed.');
    } finally {
      setSmokeRunning(false);
    }
  };

  const handleStop = async () => {
    await window.sovereign?.runtime?.stop?.();
    await loadStatus();
  };

  return (
    <section aria-labelledby="runtime-panel-heading">
      <h3
        id="runtime-panel-heading"
        style={{
          fontSize: 'var(--sov-font-size-400)',
          fontWeight: 'var(--sov-font-weight-semibold)',
          color: 'var(--sov-color-text-primary)',
          marginBottom: 'var(--sov-space-4)',
        }}
      >
        Runtime Adapters
      </h3>

      {adapters.length === 0 ? (
        <p style={{ color: 'var(--sov-color-text-secondary)', fontSize: 'var(--sov-font-size-200)' }}>
          No runtime adapters detected. Install llama.cpp or Transformers locally to enable local inference.
        </p>
      ) : (
        <ul aria-label="Runtime adapters" style={{ listStyle: 'none', padding: 0, margin: '0 0 var(--sov-space-4)' }}>
          {adapters.map(a => <_AdapterRow key={a.adapter_id} adapter={a} />)}
        </ul>
      )}

      <div style={{ display: 'flex', gap: 'var(--sov-space-3)', flexWrap: 'wrap', marginBottom: 'var(--sov-space-4)' }}>
        <button
          className="sov-btn sov-btn--secondary"
          type="button"
          disabled={probing}
          aria-label={probing ? 'Probing runtimes…' : 'Probe installed runtimes'}
          onClick={handleProbe}
        >
          {probing ? 'Probing…' : 'Probe Runtimes'}
        </button>

        {modelId && (
          <button
            className="sov-btn sov-btn--secondary"
            type="button"
            disabled={smokeRunning || !adapters.some(a => a.availability_state === 'supported')}
            aria-label="Run controlled smoke test with fixed prompt"
            onClick={handleSmokeTest}
          >
            {smokeRunning ? 'Running…' : 'Run Smoke Test'}
          </button>
        )}

        {status?.state === 'busy' && (
          <button
            className="sov-btn sov-btn--destructive"
            type="button"
            aria-label="Stop current runtime execution"
            onClick={handleStop}
          >
            Stop Runtime
          </button>
        )}
      </div>

      {status && (
        <div aria-live="polite" style={{ fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-secondary)', marginBottom: 'var(--sov-space-3)' }}>
          Runtime status: <strong>{status.state}</strong>
          {status.active_model_id && ` — active model: (redacted)`}
        </div>
      )}

      {smokeResult && (
        <div
          role="alert"
          aria-live="assertive"
          style={{
            background: 'var(--sov-color-surface-raised)',
            border: '1px solid var(--sov-color-border-subtle)',
            borderRadius: 'var(--sov-radius-2)',
            padding: 'var(--sov-space-3)',
            fontSize: 'var(--sov-font-size-200)',
            marginBottom: 'var(--sov-space-3)',
          }}
        >
          <strong>Smoke test:</strong> {smokeResult}
        </div>
      )}

      {warnings.length > 0 && (
        <div role="alert" aria-label="Runtime warnings">
          {warnings.map((w, i) => (
            <p key={i} style={{ fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-feedback-warning)' }}>
              ⚠ {w}
            </p>
          ))}
        </div>
      )}
    </section>
  );
}
