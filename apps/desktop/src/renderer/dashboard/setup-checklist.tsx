import type { ReactElement } from 'react';
import { Card, Stack } from '@sovereign/design-system';

interface ChecklistItem {
  readonly label: string;
  readonly done: boolean;
  readonly note?: string;
}

const CHECKLIST: readonly ChecklistItem[] = [
  { label: 'Desktop foundation',   done: true,  note: 'Step 13' },
  { label: 'Navigation shell',     done: true,  note: 'Step 14' },
  { label: 'Design system',        done: true,  note: 'Step 15' },
  { label: 'Component library',    done: true,  note: 'Step 16' },
  { label: 'Dashboard',            done: true,  note: 'Step 17' },
  { label: 'Onboarding',           done: true,  note: 'Step 17' },
  { label: 'Settings',             done: true,  note: 'Step 17' },
  { label: 'Python backend',       done: false, note: 'Phase 4' },
  { label: 'Local model runtime',  done: false, note: 'Phase 5' },
  { label: 'External providers',   done: false, note: 'Phase 5' },
  { label: 'Agents',               done: false, note: 'Phase 6' },
  { label: 'Memory and knowledge', done: false, note: 'Phase 8' },
];

export function SetupChecklist(): ReactElement {
  return (
    <Card variant="raised" padding="md">
      <Card.Header>
        <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
          Project Readiness
        </h3>
      </Card.Header>
      <Card.Body>
        <Stack gap={2}>
          {CHECKLIST.map((item) => (
            <div
              key={item.label}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 'var(--sov-space-3)',
                fontSize: 'var(--sov-font-size-300)',
              }}
            >
              <span
                aria-hidden="true"
                style={{
                  width: '16px',
                  height: '16px',
                  borderRadius: 'var(--sov-radius-sm)',
                  background: item.done ? 'var(--sov-color-success-bg)' : 'var(--sov-color-surface-overlay)',
                  border: `1px solid ${item.done ? 'var(--sov-color-success-border)' : 'var(--sov-color-border-default)'}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '10px',
                  color: 'var(--sov-color-success-text)',
                  flexShrink: 0,
                }}
              >
                {item.done ? '✓' : ''}
              </span>
              <span style={{ color: item.done ? 'var(--sov-color-text-primary)' : 'var(--sov-color-text-tertiary)', flex: 1 }}>
                {item.label}
                <span className="sov-visually-hidden">{item.done ? ' — complete' : ' — not yet configured'}</span>
              </span>
              {item.note !== undefined && (
                <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-muted, var(--sov-color-text-tertiary))', flexShrink: 0 }}>
                  {item.note}
                </span>
              )}
            </div>
          ))}
        </Stack>
      </Card.Body>
    </Card>
  );
}
