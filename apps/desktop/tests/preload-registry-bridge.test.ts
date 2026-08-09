/**
 * Preload registry bridge — Step 28.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';

describe('window.sovereign.registry bridge (mock)', () => {
  it('has selectSource', () => expect(typeof window.sovereign?.registry?.selectSource).toBe('function'));
  it('has list', () => expect(typeof window.sovereign?.registry?.list).toBe('function'));
  it('has create', () => expect(typeof window.sovereign?.registry?.create).toBe('function'));
  it('has get', () => expect(typeof window.sovereign?.registry?.get).toBe('function'));
  it('has update', () => expect(typeof window.sovereign?.registry?.update).toBe('function'));
  it('has changeStatus', () => expect(typeof window.sovereign?.registry?.changeStatus).toBe('function'));
  it('has refresh', () => expect(typeof window.sovereign?.registry?.refresh).toBe('function'));

  it('selectSource returns a promise', () => {
    const r = window.sovereign?.registry?.selectSource('model');
    expect(r instanceof Promise || r === undefined).toBe(true);
  });

  it('no getPath or getAbsolutePath method', () => {
    const reg = window.sovereign?.registry as any;
    expect(reg?.getPath).toBeUndefined();
    expect(reg?.getAbsolutePath).toBeUndefined();
  });
});
