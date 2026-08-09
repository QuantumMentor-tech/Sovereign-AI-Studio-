/**
 * Navigation registry contract tests.
 */
import { describe, it, expect } from 'vitest';
import {
  NAVIGATION_ITEMS,
  NAVIGATION_GROUPS,
  ROUTE_MAP,
  GROUP_MAP,
  DEFAULT_ROUTE_ID,
  resolveRoute,
} from '../src/renderer/navigation/navigation-registry.js';

const APPROVED_ROUTE_IDS = new Set([
  'home', 'workspaces', 'agents', 'models', 'knowledge',
  'tools', 'model-lab', 'activity', 'settings',
]);

describe('Navigation registry', () => {
  it('has exactly nine approved routes', () => {
    expect(NAVIGATION_ITEMS).toHaveLength(9);
  });

  it('route IDs are unique', () => {
    const ids = NAVIGATION_ITEMS.map((i) => i.id);
    const unique = new Set(ids);
    expect(unique.size).toBe(ids.length);
  });

  it('route labels are non-empty', () => {
    for (const item of NAVIGATION_ITEMS) {
      expect(item.label.length, `Label empty for ${item.id}`).toBeGreaterThan(0);
    }
  });

  it('every route has a valid group', () => {
    const validGroups = new Set(['primary', 'development', 'system']);
    for (const item of NAVIGATION_ITEMS) {
      expect(validGroups.has(item.group), `Invalid group for ${item.id}`).toBe(true);
    }
  });

  it('every route has an icon ID', () => {
    for (const item of NAVIGATION_ITEMS) {
      expect(item.iconId.length, `Icon missing for ${item.id}`).toBeGreaterThan(0);
    }
  });

  it('every placeholder has future phase and step', () => {
    for (const item of NAVIGATION_ITEMS) {
      if (item.availability === 'placeholder') {
        expect(item.futureOwnerPhase, `Missing phase for ${item.id}`).toBeGreaterThan(0);
        expect(item.futureOwnerStep, `Missing step for ${item.id}`).toBeGreaterThan(0);
      }
    }
  });

  it('home route is available', () => {
    const home = ROUTE_MAP.get('home');
    expect(home?.availability).toBe('available');
  });

  it('settings route is available', () => {
    const settings = ROUTE_MAP.get('settings');
    expect(settings?.availability).toBe('available');
  });

  it('all non-home non-settings non-activity non-workspaces non-models routes are placeholders', () => {
    for (const item of NAVIGATION_ITEMS) {
      if (item.id !== 'home' && item.id !== 'settings' && item.id !== 'activity' && item.id !== 'workspaces' && item.id !== 'models') {
        expect(item.availability, `Expected placeholder for ${item.id}`).toBe('placeholder');
      }
    }
  });

  it('models route is available in Step 28', () => {
    expect(ROUTE_MAP.get('models')?.availability).toBe('available');
  });

  it('workspaces route is available in Step 27', () => {
    expect(ROUTE_MAP.get('workspaces')?.availability).toBe('available');
  });

  it('activity route is available in Step 22', () => {
    expect(ROUTE_MAP.get('activity')?.availability).toBe('available');
  });

  it('settings belongs to system group', () => {
    expect(ROUTE_MAP.get('settings')?.group).toBe('system');
  });

  it('model-lab belongs to development group', () => {
    expect(ROUTE_MAP.get('model-lab')?.group).toBe('development');
  });

  it('default route is home', () => {
    expect(DEFAULT_ROUTE_ID).toBe('home');
  });

  it('only approved route IDs exist', () => {
    for (const item of NAVIGATION_ITEMS) {
      expect(APPROVED_ROUTE_IDS.has(item.id), `Unapproved route: ${item.id}`).toBe(true);
    }
  });

  it('resolveRoute returns default for unknown input', () => {
    expect(resolveRoute('not-a-route')).toBe(DEFAULT_ROUTE_ID);
    expect(resolveRoute(null)).toBe(DEFAULT_ROUTE_ID);
    expect(resolveRoute(undefined)).toBe(DEFAULT_ROUTE_ID);
    expect(resolveRoute(42)).toBe(DEFAULT_ROUTE_ID);
  });

  it('resolveRoute returns valid known route', () => {
    expect(resolveRoute('agents')).toBe('agents');
    expect(resolveRoute('settings')).toBe('settings');
  });

  it('three navigation groups exist', () => {
    expect(NAVIGATION_GROUPS).toHaveLength(3);
  });

  it('group IDs are primary, development, system', () => {
    const ids = new Set(NAVIGATION_GROUPS.map((g) => g.id));
    expect(ids.has('primary')).toBe(true);
    expect(ids.has('development')).toBe(true);
    expect(ids.has('system')).toBe(true);
  });

  it('all groups in ROUTE_MAP are in GROUP_MAP', () => {
    for (const item of NAVIGATION_ITEMS) {
      expect(GROUP_MAP.has(item.group), `Group not in map: ${item.group}`).toBe(true);
    }
  });
});
