import type { ReactNode } from 'react';

type StatusVariant = 'ready' | 'pending' | 'unavailable' | 'error';

interface FoundationCardProps {
  readonly label: string;
  readonly status: StatusVariant;
  readonly detail?: string;
  readonly children?: ReactNode;
}

const STATUS_COLORS: Record<StatusVariant, string> = {
  ready:       'var(--color-success)',
  pending:     'var(--color-warning)',
  unavailable: 'var(--color-text-muted)',
  error:       'var(--color-error)',
};

const STATUS_LABELS: Record<StatusVariant, string> = {
  ready:       'Ready',
  pending:     'Pending',
  unavailable: 'Not configured',
  error:       'Error',
};

/**
 * FoundationCard — small reusable status card for the foundation screen.
 * Uses CSS design tokens. Avoids hardcoded colors.
 * Not a design-system component — local to the desktop package.
 */
export function FoundationCard({
  label,
  status,
  detail,
  children,
}: FoundationCardProps): React.ReactElement {
  const statusColor = STATUS_COLORS[status];
  const statusLabel = STATUS_LABELS[status];

  return (
    <article
      style={{
        background: 'var(--color-surface)',
        border: '1px solid var(--color-border)',
        borderRadius: 'var(--radius-md)',
        padding: 'var(--space-4)',
        display: 'flex',
        flexDirection: 'column',
        gap: 'var(--space-2)',
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <span
          style={{
            fontSize: '0.875rem',
            fontWeight: 500,
            color: 'var(--color-text-secondary)',
          }}
        >
          {label}
        </span>
        <span
          aria-label={`Status: ${statusLabel}`}
          style={{
            fontSize: '0.75rem',
            fontWeight: 600,
            color: statusColor,
            background: `${statusColor}18`,
            padding: '2px 8px',
            borderRadius: '999px',
            border: `1px solid ${statusColor}40`,
          }}
        >
          {statusLabel}
        </span>
      </div>
      {detail !== undefined && (
        <p style={{ fontSize: '0.8125rem', color: 'var(--color-text-muted)', margin: 0 }}>
          {detail}
        </p>
      )}
      {children}
    </article>
  );
}
