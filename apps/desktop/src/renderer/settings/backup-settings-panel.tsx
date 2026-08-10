/**
 * Backup and Recovery settings panel — Step 30.
 * No paths displayed. Uses IPC tokens. Accessible. No native confirm().
 */
import type { ReactElement } from 'react';

function _Section({ title, children }: { title: string; children: React.ReactNode }): ReactElement {
  return (
    <section
      aria-labelledby={`backup-section-${title.replace(/\s/g, '-').toLowerCase()}`}
      style={{ marginBottom: 'var(--sov-space-8)' }}
    >
      <h3
        id={`backup-section-${title.replace(/\s/g, '-').toLowerCase()}`}
        style={{
          fontSize: 'var(--sov-font-size-400)',
          fontWeight: 'var(--sov-font-weight-semibold)',
          color: 'var(--sov-color-text-primary)',
          marginBottom: 'var(--sov-space-4)',
        }}
      >
        {title}
      </h3>
      {children}
    </section>
  );
}

function _WarningBanner(): ReactElement {
  return (
    <div
      role="alert"
      aria-live="polite"
      style={{
        background: 'var(--sov-color-surface-raised)',
        border: '1px solid var(--sov-color-border-subtle)',
        borderRadius: 'var(--sov-radius-2)',
        padding: 'var(--sov-space-3) var(--sov-space-4)',
        marginBottom: 'var(--sov-space-4)',
        fontSize: 'var(--sov-font-size-200)',
        color: 'var(--sov-color-text-secondary)',
      }}
    >
      <strong>⚠ Not encrypted:</strong> Backup files may contain private local data and are not
      encrypted by Sovereign AI Studio. Store them in a trusted location.
    </div>
  );
}

export function BackupSettingsPanel(): ReactElement {
  return (
    <div className="sov-backup-settings" role="region" aria-label="Backup and Recovery">
      <_WarningBanner />

      <_Section title="Full Backup">
        <p style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)', marginBottom: 'var(--sov-space-3)' }}>
          Creates a local recovery package containing a complete copy of your database.
          The backup file may contain private data including registered file names.
        </p>
        <button
          className="sov-btn sov-btn--primary"
          type="button"
          aria-label="Create a full backup"
          onClick={() => {
            window.sovereign?.backup?.selectOutput?.().then?.((result: unknown) => {
              const r = result as { cancelled?: boolean; token?: string };
              if (r?.cancelled) return;
              if (r?.token) {
                window.sovereign?.backup?.create?.(r.token, false);
              }
            });
          }}
        >
          Create Backup
        </button>
      </_Section>

      <_Section title="Portable Export">
        <p style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)', marginBottom: 'var(--sov-space-3)' }}>
          Creates a sanitized, portable export of your user records. Private file paths
          are excluded. Exported records contain metadata only.
        </p>
        <button
          className="sov-btn sov-btn--secondary"
          type="button"
          aria-label="Create a portable export"
          onClick={() => {
            window.sovereign?.export?.selectOutput?.().then?.((result: unknown) => {
              const r = result as { cancelled?: boolean; token?: string };
              if (r?.cancelled) return;
              if (r?.token) {
                window.sovereign?.export?.create?.(r.token);
              }
            });
          }}
        >
          Create Export
        </button>
      </_Section>

      <_Section title="Portable Import">
        <p style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)', marginBottom: 'var(--sov-space-3)' }}>
          Merges records from a portable export into your current database.
          Your existing data is not replaced.
        </p>
        <button
          className="sov-btn sov-btn--secondary"
          type="button"
          aria-label="Select export file to import"
          onClick={() => {
            window.sovereign?.import?.selectInput?.().then?.((result: unknown) => {
              const r = result as { cancelled?: boolean; token?: string };
              if (r?.cancelled) return;
              if (r?.token) {
                window.sovereign?.import?.plan?.(r.token);
              }
            });
          }}
        >
          Select Export
        </button>
      </_Section>

      <_Section title="Full Restore">
        <p style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)', marginBottom: 'var(--sov-space-3)' }}>
          Replaces the current database with a verified full backup. A safety backup
          of your current data will be created automatically before restore begins.
          Restore will roll back automatically if verification fails.
        </p>
        <p
          style={{
            fontSize: 'var(--sov-font-size-100)',
            color: 'var(--sov-color-feedback-warning)',
            marginBottom: 'var(--sov-space-3)',
          }}
          aria-live="polite"
        >
          Warning: Restore replaces all current data. This cannot be undone without the safety backup.
        </p>
        <button
          className="sov-btn sov-btn--destructive"
          type="button"
          aria-label="Select backup file to restore"
          onClick={() => {
            window.sovereign?.recovery?.selectBackup?.().then?.((result: unknown) => {
              const r = result as { cancelled?: boolean; token?: string };
              if (r?.cancelled) return;
              if (r?.token) {
                window.sovereign?.recovery?.validate?.(r.token);
              }
            });
          }}
        >
          Select Backup to Restore
        </button>
      </_Section>

      <_Section title="Recovery History">
        <p style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)', marginBottom: 'var(--sov-space-3)' }}>
          Recent backup and restore operations. No file paths are displayed.
        </p>
        <button
          className="sov-btn sov-btn--ghost"
          type="button"
          aria-label="View recovery history"
          onClick={() => window.sovereign?.recovery?.getHistory?.()}
        >
          View Recovery History
        </button>
      </_Section>
    </div>
  );
}
