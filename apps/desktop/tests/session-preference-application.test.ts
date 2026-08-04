/**
 * Session preference application tests — verifies document attribute behavior.
 * @vitest-environment jsdom
 */
import { describe, it, expect, afterEach } from 'vitest';
import {
  applySessionPreferences,
  cleanupSessionPreferenceAttributes,
} from '../src/renderer/experience/apply-session-preferences.js';

afterEach(() => {
  cleanupSessionPreferenceAttributes();
});

describe('applySessionPreferences', () => {
  it('sets comfortable density attribute', () => {
    applySessionPreferences('comfortable', 'system');
    expect(document.documentElement.getAttribute('data-density')).toBe('comfortable');
  });

  it('sets compact density attribute', () => {
    applySessionPreferences('compact', 'system');
    expect(document.documentElement.getAttribute('data-density')).toBe('compact');
  });

  it('sets system motion attribute', () => {
    applySessionPreferences('comfortable', 'system');
    expect(document.documentElement.getAttribute('data-motion')).toBe('system');
  });

  it('sets reduced motion attribute', () => {
    applySessionPreferences('comfortable', 'reduced');
    expect(document.documentElement.getAttribute('data-motion')).toBe('reduced');
  });

  it('falls back to comfortable for invalid density', () => {
    applySessionPreferences('invalid-density' as never, 'system');
    expect(document.documentElement.getAttribute('data-density')).toBe('comfortable');
  });

  it('falls back to system for invalid motion', () => {
    applySessionPreferences('comfortable', 'invalid-motion' as never);
    expect(document.documentElement.getAttribute('data-motion')).toBe('system');
  });

  it('does not change data-theme', () => {
    document.documentElement.setAttribute('data-theme', 'dark');
    applySessionPreferences('compact', 'reduced');
    expect(document.documentElement.getAttribute('data-theme')).toBe('dark');
  });

  it('cleanup removes data-density and data-motion', () => {
    applySessionPreferences('compact', 'reduced');
    cleanupSessionPreferenceAttributes();
    expect(document.documentElement.getAttribute('data-density')).toBeNull();
    expect(document.documentElement.getAttribute('data-motion')).toBeNull();
  });
});
