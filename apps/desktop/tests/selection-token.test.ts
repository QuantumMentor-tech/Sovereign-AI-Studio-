/**
 * Selection token store — Step 28.
 */
import { describe, it, expect, afterEach } from 'vitest';
import {
  createSelectionToken,
  consumeSelectionToken,
  clearAllTokens,
  getTokenCount,
} from '../src/main/registry/source-selection-token-store.js';

afterEach(() => clearAllTokens());

describe('SelectionTokenStore', () => {
  it('creates a token with expected fields', () => {
    const entry = createSelectionToken('model', '/private/model.gguf', 'model.gguf', 1024, '.gguf');
    expect(typeof entry.token).toBe('string');
    expect(entry.token.length).toBeGreaterThan(10);
    expect(entry.safe_name).toBe('model.gguf');
    expect(entry.absolute_path).toBe('/private/model.gguf');
    expect(entry.used).toBe(false);
  });

  it('token is UUID v4 format', () => {
    const entry = createSelectionToken('dataset', '/data.csv', 'data.csv', 100, '.csv');
    expect(entry.token).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i);
  });

  it('consume returns absolute path for valid token', () => {
    const entry = createSelectionToken('model', '/private/model.gguf', 'model.gguf', 1024, '.gguf');
    const result = consumeSelectionToken(entry.token, 'model');
    expect(result).not.toBeNull();
    expect(result?.absolute_path).toBe('/private/model.gguf');
  });

  it('consume is single-use', () => {
    const entry = createSelectionToken('model', '/path.gguf', 'path.gguf', 100, '.gguf');
    consumeSelectionToken(entry.token, 'model');
    const result2 = consumeSelectionToken(entry.token, 'model');
    expect(result2).toBeNull();
  });

  it('reject wrong kind', () => {
    const entry = createSelectionToken('model', '/path.gguf', 'path.gguf', 100, '.gguf');
    const result = consumeSelectionToken(entry.token, 'dataset');
    expect(result).toBeNull();
  });

  it('reject unknown token', () => {
    expect(consumeSelectionToken('00000000-0000-4000-8000-000000000000', 'model')).toBeNull();
  });

  it('clearAllTokens removes all', () => {
    createSelectionToken('model', '/a.gguf', 'a.gguf', 1, '.gguf');
    createSelectionToken('model', '/b.gguf', 'b.gguf', 2, '.gguf');
    expect(getTokenCount()).toBe(2);
    clearAllTokens();
    expect(getTokenCount()).toBe(0);
  });
});
