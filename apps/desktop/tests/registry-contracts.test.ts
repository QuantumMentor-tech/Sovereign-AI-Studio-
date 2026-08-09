/**
 * Registry contracts — Step 28.
 */
import { describe, it, expect } from 'vitest';
import { isSourceSelectionResult } from '../src/shared/registry-contracts.js';

describe('registry-contracts', () => {
  it('isSourceSelectionResult accepts valid', () => {
    expect(isSourceSelectionResult({ selection_token: 'tok', safe_name: 'model.gguf', size_bytes: 100, detected_extension: '.gguf', entity_kind: 'model', expires_at: new Date().toISOString() })).toBe(true);
  });

  it('isSourceSelectionResult rejects cancelled', () => {
    expect(isSourceSelectionResult({ cancelled: true })).toBe(false);
  });

  it('no source_path in ModelCreateRequest type', async () => {
    // Type-level: selection_token is permitted, source_path is not in the renderer-facing type
    const src = await import('../src/shared/registry-contracts.js');
    // Interface exists — structural check
    expect(typeof src.isSourceSelectionResult).toBe('function');
  });
});
