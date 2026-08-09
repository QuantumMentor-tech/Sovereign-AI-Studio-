/**
 * Registry tabs — Step 28. Models / Datasets / Artifacts.
 * Accessible tab behavior (aria roles).
 */
import type { ReactElement } from 'react';
import type { RegistryEntityKind } from '../../shared/registry-contracts.js';

const TABS: { kind: RegistryEntityKind; label: string }[] = [
  { kind: 'model', label: 'Models' },
  { kind: 'dataset', label: 'Datasets' },
  { kind: 'artifact', label: 'Artifacts' },
];

interface RegistryTabsProps {
  readonly activeKind: RegistryEntityKind;
  readonly onSelect: (kind: RegistryEntityKind) => void;
}

export function RegistryTabs({ activeKind, onSelect }: RegistryTabsProps): ReactElement {
  return (
    <div role="tablist" aria-label="Registry types" style={{ display: 'flex', gap: 'var(--sov-space-1)', borderBottom: '1px solid var(--sov-color-border-default)', marginBottom: 'var(--sov-space-4)' }}>
      {TABS.map(({ kind, label }) => (
        <button
          key={kind}
          role="tab"
          aria-selected={activeKind === kind}
          aria-controls={`registry-panel-${kind}`}
          id={`registry-tab-${kind}`}
          onClick={() => onSelect(kind)}
          style={{
            padding: 'var(--sov-space-2) var(--sov-space-4)',
            background: 'transparent',
            border: 'none',
            borderBottom: activeKind === kind ? '2px solid var(--sov-color-accent-primary)' : '2px solid transparent',
            cursor: 'pointer',
            color: activeKind === kind ? 'var(--sov-color-text-primary)' : 'var(--sov-color-text-tertiary)',
            fontWeight: activeKind === kind ? 'var(--sov-font-weight-semibold)' : 'normal',
            fontSize: 'var(--sov-font-size-300)',
          }}
        >
          {label}
        </button>
      ))}
    </div>
  );
}
