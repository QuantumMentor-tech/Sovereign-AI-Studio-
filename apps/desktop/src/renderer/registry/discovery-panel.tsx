/**
 * Discover Local Models panel — Step 32.
 * No paths displayed. Token-based source selection.
 * Accessible. No native confirm().
 */
import type { ReactElement } from 'react';
import type { DiscoveryCandidateSummary, DiscoveryRunSummary } from '../../shared/model-discovery-contracts.js';

interface DiscoveryPanelProps {
  readonly projectId: string | null;
}

function _ConfidenceBadge({ confidence }: { confidence: string }): ReactElement {
  const colors: Record<string, string> = {
    verified: 'var(--sov-color-feedback-success)',
    reported: 'var(--sov-color-text-primary)',
    inferred: 'var(--sov-color-text-secondary)',
    unknown: 'var(--sov-color-text-tertiary)',
  };
  return (
    <span
      aria-label={`Metadata confidence: ${confidence}`}
      style={{ fontSize: 'var(--sov-font-size-100)', color: colors[confidence] || colors.unknown }}
    >
      {confidence}
    </span>
  );
}

export function DiscoveryPanel({ projectId }: DiscoveryPanelProps): ReactElement {
  if (!projectId) {
    return (
      <section aria-labelledby="discovery-heading">
        <h3 id="discovery-heading" style={{ fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)', marginBottom: 'var(--sov-space-3)' }}>
          Discover Local Models
        </h3>
        <p style={{ color: 'var(--sov-color-text-secondary)', fontSize: 'var(--sov-font-size-200)' }}>
          Select a project to discover local model files.
        </p>
      </section>
    );
  }

  const handleSelectFile = () => {
    window.sovereign?.models?.discovery?.selectSource?.('single-file').then?.((result: unknown) => {
      const r = result as { cancelled?: boolean; selection_token?: string; safe_name?: string };
      if (r?.cancelled) return;
      if (r?.selection_token) {
        window.sovereign?.models?.discovery?.start?.(r.selection_token, projectId, null);
      }
    });
  };

  const handleSelectDirectory = () => {
    window.sovereign?.models?.discovery?.selectSource?.('directory').then?.((result: unknown) => {
      const r = result as { cancelled?: boolean; selection_token?: string; safe_name?: string };
      if (r?.cancelled) return;
      if (r?.selection_token) {
        window.sovereign?.models?.discovery?.start?.(r.selection_token, projectId, null);
      }
    });
  };

  return (
    <section aria-labelledby="discovery-heading">
      <h3
        id="discovery-heading"
        style={{
          fontSize: 'var(--sov-font-size-400)',
          fontWeight: 'var(--sov-font-weight-semibold)',
          color: 'var(--sov-color-text-primary)',
          marginBottom: 'var(--sov-space-4)',
        }}
      >
        Discover Local Models
      </h3>

      <p style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)', marginBottom: 'var(--sov-space-4)' }}>
        Scan a local file or directory for model packages.
        No files are moved, copied, or modified.
        Source paths remain private.
      </p>

      <div style={{ display: 'flex', gap: 'var(--sov-space-3)', marginBottom: 'var(--sov-space-6)' }}>
        <button
          className="sov-btn sov-btn--primary"
          type="button"
          aria-label="Select a model file to discover"
          onClick={handleSelectFile}
        >
          Select Model File
        </button>
        <button
          className="sov-btn sov-btn--secondary"
          type="button"
          aria-label="Select a model directory to discover"
          onClick={handleSelectDirectory}
        >
          Select Model Directory
        </button>
      </div>

      <div aria-live="polite" aria-label="Discovery status">
        <p style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
          Select a file or directory above to start discovery.
        </p>
      </div>
    </section>
  );
}
