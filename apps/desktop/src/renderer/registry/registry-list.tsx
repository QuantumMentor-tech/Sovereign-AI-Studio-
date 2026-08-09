/**
 * Registry list — Step 28. Shows records by kind. Empty state. No paths.
 */
import type { ReactElement } from 'react';
import { Card } from '@sovereign/design-system';
import type { RegistryEntityKind, RegistryAvailabilityState } from '../../shared/registry-contracts.js';
import { AvailabilityBadge } from './availability-badge.js';

const EMPTY_MESSAGES: Record<RegistryEntityKind, string> = {
  model:    'No models are registered in this project.',
  dataset:  'No datasets are registered in this project.',
  artifact: 'No artifacts are registered in this project.',
};

interface RegistryListProps {
  readonly kind: RegistryEntityKind;
  readonly items: readonly Record<string, unknown>[];
  readonly selectedId: string | null;
  readonly onSelect: (id: string) => void;
}

export function RegistryList({ kind, items, selectedId, onSelect }: RegistryListProps): ReactElement {
  const idKey = kind === 'model' ? 'model_id' : kind === 'dataset' ? 'dataset_id' : 'artifact_id';

  if (items.length === 0) {
    return (
      <Card variant="outlined" padding="md">
        <Card.Body>
          <p style={{ margin: 0, color: 'var(--sov-color-text-tertiary)', fontSize: 'var(--sov-font-size-200)' }}>
            {EMPTY_MESSAGES[kind]}
          </p>
        </Card.Body>
      </Card>
    );
  }

  return (
    <Card variant="outlined" padding="md">
      <Card.Body>
        <ul role="listbox" aria-label={`${kind} list`} style={{ listStyle: 'none', margin: 0, padding: 0 }}>
          {items.map(item => {
            const id = item[idKey] as string;
            const name = item['name'] as string;
            const avail = item['availability_state'] as RegistryAvailabilityState;
            const status = item['status'] as string;
            return (
              <li key={id} role="option" aria-selected={selectedId === id}>
                <button
                  onClick={() => onSelect(id)}
                  aria-pressed={selectedId === id}
                  style={{
                    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    width: '100%', textAlign: 'left',
                    padding: 'var(--sov-space-2) var(--sov-space-3)',
                    background: selectedId === id ? 'var(--sov-color-surface-raised)' : 'transparent',
                    border: '1px solid transparent',
                    borderColor: selectedId === id ? 'var(--sov-color-border-default)' : 'transparent',
                    borderRadius: 'var(--sov-radius-sm)',
                    cursor: 'pointer',
                    color: 'var(--sov-color-text-primary)',
                    fontSize: 'var(--sov-font-size-200)',
                  }}
                >
                  <span>
                    {name}
                    {status === 'archived' && (
                      <span style={{ marginLeft: 'var(--sov-space-2)', color: 'var(--sov-color-text-tertiary)', fontSize: 'var(--sov-font-size-100)' }}>
                        (Archived)
                      </span>
                    )}
                  </span>
                  <AvailabilityBadge state={avail} />
                </button>
              </li>
            );
          })}
        </ul>
      </Card.Body>
    </Card>
  );
}
