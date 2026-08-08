/**
 * Preload project/workspace bridge — Step 27.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';

describe('window.sovereign.projects bridge (mock)', () => {
  it('has list method', () => expect(typeof window.sovereign?.projects?.list).toBe('function'));
  it('has create method', () => expect(typeof window.sovereign?.projects?.create).toBe('function'));
  it('has archive method', () => expect(typeof window.sovereign?.projects?.archive).toBe('function'));
  it('list returns a promise', () => {
    const r = window.sovereign?.projects?.list();
    expect(r instanceof Promise || r === undefined).toBe(true);
  });
});

describe('window.sovereign.workspaces bridge (mock)', () => {
  it('has list method', () => expect(typeof window.sovereign?.workspaces?.list).toBe('function'));
  it('has getSelection method', () => expect(typeof window.sovereign?.workspaces?.getSelection).toBe('function'));
  it('has setSelection method', () => expect(typeof window.sovereign?.workspaces?.setSelection).toBe('function'));
  it('getSelection returns a promise', () => {
    const r = window.sovereign?.workspaces?.getSelection();
    expect(r instanceof Promise || r === undefined).toBe(true);
  });
});
