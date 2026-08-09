/**
 * Vitest setup file — configures DOM matchers and safe cleanup.
 * Runs before each test file.
 * Step 23: added cancel and onEvent to jobs mock.
 */
import '@testing-library/jest-dom';

// Mock window.sovereign.backend for tests that render backend-aware components
// The real bridge is provided by the preload in production.
if (typeof window !== 'undefined') {
  const mockBackendStatus = {
    revision: 1,
    status: 'starting',
    service: 'sovereign-backend',
    backendVersion: null,
    apiProtocolVersion: null,
    capabilities: null,
    lastError: null,
    canRetry: false,
    canRestart: false,
    updatedAt: new Date().toISOString(),
  };

  (window as unknown as Record<string, unknown>)['sovereign'] = {
    desktop: {
      getAppRuntimeInfo: () => Promise.resolve({
        appName: 'Sovereign AI Studio',
        appVersion: '0.0.0',
        platform: 'win32',
        arch: 'x64',
        electronVersion: '43.1.0',
        chromiumVersion: '128.0.0',
        nodeVersion: '26.6.0',
        isDevelopment: true,
        backendStatus: 'not-configured',
      }),
    },
    backend: {
      getStatus: () => Promise.resolve(mockBackendStatus),
      restart: () => Promise.resolve({ success: false, status: mockBackendStatus, safeMessage: 'Test environment' }),
      onStatusChanged: (_listener: unknown) => () => { /* noop unsubscribe */ },
    },
    tasks: {
      getCatalog: () => Promise.resolve({ tasks: [] }),
    },
    jobs: {
      submit: () => Promise.resolve(null),
      get: () => Promise.resolve(null),
      list: () => Promise.resolve({ jobs: [], count: 0 }),
      cancel: () => Promise.resolve(null),
      onEvent: (_listener: unknown) => () => { /* noop unsubscribe */ },
    },
    health: {
      get: () => Promise.resolve({
        revision: 0,
        overall_status: 'unavailable',
        checked_at: '',
        components: [],
        safe_metrics: {},
        last_error: null,
        can_refresh: false,
      }),
      refresh: () => Promise.resolve({
        revision: 0,
        overall_status: 'unavailable',
        checked_at: '',
        components: [],
        safe_metrics: {},
        last_error: null,
        can_refresh: false,
      }),
      onChanged: (_listener: unknown) => () => { /* noop */ },
    },
    profile: {
      get: () => Promise.resolve({
        profile_id: 'local-user',
        display_name: null,
        preferred_name: null,
        locale: 'en',
        time_zone: 'UTC',
        revision: 1,
        updated_at: new Date().toISOString(),
      }),
      update: () => Promise.resolve({
        snapshot: {
          profile_id: 'local-user',
          display_name: null,
          preferred_name: null,
          locale: 'en',
          time_zone: 'UTC',
          revision: 2,
          updated_at: new Date().toISOString(),
        },
        conflict: false,
      }),
    },
    preferences: {
      get: () => Promise.resolve({
        preferences_id: 'local-preferences',
        onboarding_completed: false,
        sidebar_collapsed: false,
        restore_last_route: true,
        last_route_id: 'home',
        motion_preference: 'system',
        revision: 1,
        updated_at: new Date().toISOString(),
      }),
      update: () => Promise.resolve({
        snapshot: {
          preferences_id: 'local-preferences',
          onboarding_completed: false,
          sidebar_collapsed: false,
          restore_last_route: true,
          last_route_id: 'home',
          motion_preference: 'system',
          revision: 2,
          updated_at: new Date().toISOString(),
        },
        conflict: false,
      }),
    },
    projects: {
      list: () => Promise.resolve({ projects: [], count: 0 }),
      create: () => Promise.resolve({ snapshot: { project_id: 'p1', name: 'Test', description: null, status: 'active', revision: 1, created_at: new Date().toISOString(), updated_at: new Date().toISOString(), archived_at: null }, conflict: false }),
      get: () => Promise.resolve(null),
      update: () => Promise.resolve({ snapshot: { project_id: 'p1', name: 'Test', description: null, status: 'active', revision: 2, created_at: new Date().toISOString(), updated_at: new Date().toISOString(), archived_at: null }, conflict: false }),
      archive: () => Promise.resolve({ snapshot: { project_id: 'p1', name: 'Test', description: null, status: 'archived', revision: 2, created_at: new Date().toISOString(), updated_at: new Date().toISOString(), archived_at: new Date().toISOString() }, conflict: false }),
      restore: () => Promise.resolve({ snapshot: { project_id: 'p1', name: 'Test', description: null, status: 'active', revision: 3, created_at: new Date().toISOString(), updated_at: new Date().toISOString(), archived_at: null }, conflict: false }),
    },
    workspaces: {
      list: () => Promise.resolve({ workspaces: [], count: 0 }),
      create: () => Promise.resolve({ snapshot: { workspace_id: 'w1', project_id: 'p1', name: 'WS', description: null, workspace_type: 'general', status: 'active', revision: 1, created_at: new Date().toISOString(), updated_at: new Date().toISOString(), archived_at: null }, conflict: false }),
      get: () => Promise.resolve(null),
      update: () => Promise.resolve({ snapshot: { workspace_id: 'w1', project_id: 'p1', name: 'WS', description: null, workspace_type: 'general', status: 'active', revision: 2, created_at: new Date().toISOString(), updated_at: new Date().toISOString(), archived_at: null }, conflict: false }),
      archive: () => Promise.resolve({ snapshot: { workspace_id: 'w1', project_id: 'p1', name: 'WS', description: null, workspace_type: 'general', status: 'archived', revision: 2, created_at: new Date().toISOString(), updated_at: new Date().toISOString(), archived_at: new Date().toISOString() }, conflict: false }),
      restore: () => Promise.resolve({ snapshot: { workspace_id: 'w1', project_id: 'p1', name: 'WS', description: null, workspace_type: 'general', status: 'active', revision: 3, created_at: new Date().toISOString(), updated_at: new Date().toISOString(), archived_at: null }, conflict: false }),
      getSelection: () => Promise.resolve({ active_project_id: null, active_workspace_id: null, revision: 1, updated_at: new Date().toISOString() }),
      setSelection: () => Promise.resolve({ snapshot: { active_project_id: null, active_workspace_id: null, revision: 2, updated_at: new Date().toISOString() }, conflict: false }),
    },
    registry: {
      selectSource: () => Promise.resolve({ cancelled: true }),
      list: () => Promise.resolve({ items: [], count: 0 }),
      create: () => Promise.resolve(null),
      get: () => Promise.resolve(null),
      update: () => Promise.resolve({ data: null, conflict: false }),
      changeStatus: () => Promise.resolve({ data: null, conflict: false }),
      refresh: () => Promise.resolve(null),
    },
  };
}
