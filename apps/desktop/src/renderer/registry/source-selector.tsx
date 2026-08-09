/**
 * Source selector — Step 28. Opens native dialog. Never exposes path.
 */
import { useState, type ReactElement } from 'react';
import { Button } from '@sovereign/design-system';
import type { RegistryEntityKind, SourceSelectionResult } from '../../shared/registry-contracts.js';
import { isSourceSelectionResult } from '../../shared/registry-contracts.js';

interface SourceSelectorProps {
  readonly kind: RegistryEntityKind;
  readonly onSelected: (result: SourceSelectionResult) => void;
  readonly disabled?: boolean;
}

export function SourceSelector({ kind, onSelected, disabled }: SourceSelectorProps): ReactElement {
  const [selected, setSelected] = useState<SourceSelectionResult | null>(null);
  const [selecting, setSelecting] = useState(false);

  const handleSelect = async () => {
    setSelecting(true);
    try {
      const outcome = await window.sovereign?.registry?.selectSource(kind);
      if (outcome && isSourceSelectionResult(outcome)) {
        setSelected(outcome);
        onSelected(outcome);
      }
      // If cancelled — do nothing (not an error)
    } catch {
      // Selection service error
    } finally {
      setSelecting(false);
    }
  };

  return (
    <div>
      <Button
        variant="ghost"
        size="sm"
        onClick={() => { void handleSelect(); }}
        disabled={disabled || selecting}
        aria-busy={selecting ? 'true' : undefined}
        aria-label={`Select local ${kind} file`}
      >
        {selecting ? 'Selecting…' : selected ? 'Change File' : 'Select File'}
      </Button>
      {selected && (
        <div style={{ marginTop: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-secondary)' }}>
          <span aria-live="polite">
            Selected: <strong>{selected.safe_name}</strong>
            {' '}({Math.round(selected.size_bytes / 1024)} KB)
          </span>
          <br />
          <span style={{ color: 'var(--sov-color-text-tertiary)' }}>
            Token expires at {new Date(selected.expires_at).toLocaleTimeString()}
          </span>
        </div>
      )}
    </div>
  );
}
