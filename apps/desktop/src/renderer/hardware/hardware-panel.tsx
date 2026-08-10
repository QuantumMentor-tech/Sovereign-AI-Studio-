/**
 * Hardware and Runtime Readiness panel — Step 31.
 * No paths. No serials. No hostnames. No UUIDs.
 * Accessible. Screen-reader friendly.
 */
import type { ReactElement } from 'react';
import { useState, useEffect, useCallback } from 'react';
import type { HardwareSnapshot } from '../../shared/hardware-contracts.js';
import { formatBytes } from '../../shared/hardware-contracts.js';

function _Row({ label, value }: { label: string; value: string | null }): ReactElement {
  return (
    <div style={{ display: 'flex', gap: 'var(--sov-space-4)', marginBottom: 'var(--sov-space-1)' }}>
      <dt style={{
        fontSize: 'var(--sov-font-size-100)',
        color: 'var(--sov-color-text-secondary)',
        minWidth: '180px',
        flexShrink: 0,
      }}>{label}</dt>
      <dd style={{ fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-primary)', margin: 0 }}>
        {value ?? 'Unknown'}
      </dd>
    </div>
  );
}

interface HardwarePanelProps {
  readonly initialSnapshot?: HardwareSnapshot | null;
}

export function HardwarePanel({ initialSnapshot = null }: HardwarePanelProps): ReactElement {
  const [snapshot, setSnapshot] = useState<HardwareSnapshot | null>(initialSnapshot);
  const [loading, setLoading] = useState(false);
  const [lastRefresh, setLastRefresh] = useState<string | null>(null);
  const [warnings, setWarnings] = useState<string[]>([]);

  const load = useCallback(async (force: boolean = false) => {
    setLoading(true);
    try {
      const result = force
        ? await window.sovereign?.hardware?.refresh?.()
        : await window.sovereign?.hardware?.get?.();
      if (result && typeof result === 'object' && 'snapshot' in result) {
        const r = result as { snapshot: HardwareSnapshot };
        setSnapshot(r.snapshot);
        setLastRefresh(new Date().toLocaleTimeString());
        setWarnings(r.snapshot.warnings ?? []);
      }
    } catch {
      // Non-fatal — keep last snapshot
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load(false);
  }, [load]);

  const cpu = snapshot?.cpu;
  const memory = snapshot?.memory;
  const storage = snapshot?.storage;
  const rh = snapshot?.runtime_hints;

  return (
    <section
      aria-labelledby="hardware-panel-heading"
      className="sov-hardware-panel"
      style={{ marginBottom: 'var(--sov-space-6)' }}
    >
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 'var(--sov-space-4)' }}>
        <h3
          id="hardware-panel-heading"
          style={{ fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)', margin: 0 }}
        >
          Hardware &amp; Runtime Readiness
        </h3>
        <button
          className="sov-btn sov-btn--ghost"
          type="button"
          aria-label={loading ? 'Refreshing hardware information…' : 'Refresh hardware information'}
          disabled={loading}
          onClick={() => load(true)}
          style={{ fontSize: 'var(--sov-font-size-100)' }}
        >
          {loading ? 'Refreshing…' : 'Refresh'}
        </button>
      </div>

      {warnings.length > 0 && (
        <div role="alert" aria-label="Hardware detection warnings" style={{
          background: 'var(--sov-color-surface-raised)',
          border: '1px solid var(--sov-color-border-subtle)',
          borderRadius: 'var(--sov-radius-2)',
          padding: 'var(--sov-space-2) var(--sov-space-3)',
          marginBottom: 'var(--sov-space-3)',
          fontSize: 'var(--sov-font-size-100)',
        }}>
          {warnings.map((w, i) => (
            <p key={i} style={{ margin: 0, color: 'var(--sov-color-text-secondary)' }}>⚠ {w}</p>
          ))}
        </div>
      )}

      {snapshot ? (
        <dl>
          <_Row label="Resource Tier" value={snapshot.resource_tier ?? 'Unknown'} />
          <_Row label="CPU Architecture" value={cpu?.architecture ?? null} />
          <_Row label="Logical Cores" value={cpu?.logical_core_count?.toString() ?? null} />
          <_Row label="Physical Cores" value={cpu?.physical_core_count?.toString() ?? null} />
          <_Row label="Total Memory" value={formatBytes(memory?.total_bytes ?? null)} />
          <_Row label="Available Memory" value={formatBytes(memory?.available_bytes ?? null)} />
          <_Row label="Data Volume Free" value={formatBytes(storage?.free_bytes ?? null)} />
          <_Row label="Accelerators" value={
            snapshot.devices.length === 0
              ? 'None detected'
              : snapshot.devices.map(d => d.name ?? d.compute_backend_hint).join(', ')
          } />
          <_Row label="CPU Execution Ready" value={rh?.cpu_execution_possible ? 'Yes' : 'No'} />
          <_Row label="Accelerator Detected" value={rh?.accelerator_detected ? 'Yes' : 'No'} />
          <_Row label="Model Runtime" value="Not installed (Step 31)" />
          <_Row label="Local Inference Ready" value={rh?.local_inference_ready ? 'Yes' : 'No — see runtime step'} />
          {lastRefresh && <_Row label="Last Detected" value={snapshot.detected_at} />}
        </dl>
      ) : (
        <p style={{ color: 'var(--sov-color-text-secondary)', fontSize: 'var(--sov-font-size-200)' }}
           aria-live="polite">
          {loading ? 'Detecting hardware…' : 'Hardware information not yet loaded.'}
        </p>
      )}
    </section>
  );
}
