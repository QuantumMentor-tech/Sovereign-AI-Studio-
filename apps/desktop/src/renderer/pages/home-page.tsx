import type { ReactElement } from 'react';

export function HomePage(): ReactElement {
  return (
    <section aria-labelledby="home-heading">
      <h2
        id="home-heading"
        style={{
          fontSize: '1rem',
          fontWeight: 600,
          color: 'var(--color-text-secondary)',
          marginBottom: 'var(--space-5)',
        }}
      >
        Desktop Foundation
      </h2>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))',
          gap: 'var(--space-4)',
          marginBottom: 'var(--space-6)',
        }}
      >
        <StatusCard label="Navigation shell" status="ready" detail="Phase 3 Step 14" />
        <StatusCard label="Desktop renderer" status="ready" detail="Electron · React · TypeScript" />
        <StatusCard label="Python backend" status="unavailable" detail="Phase 4" />
        <StatusCard label="Local models" status="unavailable" detail="Phase 5" />
        <StatusCard label="Specialist agents" status="unavailable" detail="Phase 6" />
        <StatusCard label="Tool runtime" status="unavailable" detail="Phase 7" />
      </div>

      <div
        style={{
          background: 'var(--color-surface)',
          border: '1px solid var(--color-border)',
          borderRadius: 'var(--radius-md)',
          padding: 'var(--space-5)',
          maxWidth: '560px',
        }}
      >
        <h3
          style={{
            fontSize: '0.875rem',
            fontWeight: 600,
            color: 'var(--color-text-primary)',
            marginBottom: 'var(--space-2)',
          }}
        >
          What's implemented
        </h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--color-text-muted)', margin: 0 }}>
          The navigation shell, sidebar, workspace header, page header, breadcrumbs, content
          viewport, and status bar are structural foundations. All navigation destinations are
          listed — most are honest placeholders pending their respective implementation phases.
          The Python backend, models, agents, tools, knowledge, and memory systems are not yet
          implemented.
        </p>
      </div>
    </section>
  );
}

function StatusCard({
  label,
  status,
  detail,
}: {
  label: string;
  status: 'ready' | 'unavailable';
  detail: string;
}): ReactElement {
  const statusColor = status === 'ready' ? 'var(--color-success)' : 'var(--color-text-muted)';
  const statusLabel = status === 'ready' ? 'Ready' : 'Not configured';

  return (
    <div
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
        <span style={{ fontSize: '0.875rem', fontWeight: 500, color: 'var(--color-text-secondary)' }}>
          {label}
        </span>
        <span
          style={{
            fontSize: '0.7rem',
            fontWeight: 600,
            color: statusColor,
            background: `${statusColor}18`,
            padding: '2px 7px',
            borderRadius: '999px',
          }}
          aria-label={`Status: ${statusLabel}`}
        >
          {statusLabel}
        </span>
      </div>
      <p style={{ margin: 0, fontSize: '0.8125rem', color: 'var(--color-text-muted)' }}>{detail}</p>
    </div>
  );
}
