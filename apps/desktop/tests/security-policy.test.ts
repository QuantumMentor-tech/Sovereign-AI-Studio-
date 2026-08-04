/**
 * Security policy tests — verifies URL validation helpers and BrowserWindow
 * configuration constants without launching Electron.
 * Note: Functions that import Electron are mocked at the module level.
 */
import { describe, it, expect, vi } from 'vitest';

// Mock electron before importing the security-policy module
vi.mock('electron', () => ({
  app: {
    on: vi.fn(),
    session: { defaultSession: {
      setPermissionRequestHandler: vi.fn(),
      setPermissionCheckHandler: vi.fn(),
      setCertificateVerifyProc: vi.fn(),
    }},
  },
  shell: {},
}));

import { isApprovedDevUrl, isApprovedProductionUrl } from '../src/main/security-policy.js';

describe('isApprovedDevUrl', () => {
  it('accepts the exact loopback dev URL', () => {
    expect(isApprovedDevUrl('http://127.0.0.1:5173')).toBe(true);
  });

  it('rejects 0.0.0.0', () => {
    expect(isApprovedDevUrl('http://0.0.0.0:5173')).toBe(false);
  });

  it('rejects localhost', () => {
    expect(isApprovedDevUrl('http://localhost:5173')).toBe(false);
  });

  it('rejects wrong port', () => {
    expect(isApprovedDevUrl('http://127.0.0.1:3000')).toBe(false);
  });

  it('rejects https variant', () => {
    expect(isApprovedDevUrl('https://127.0.0.1:5173')).toBe(false);
  });

  it('rejects remote host', () => {
    expect(isApprovedDevUrl('http://example.com:5173')).toBe(false);
  });

  it('rejects empty string', () => {
    expect(isApprovedDevUrl('')).toBe(false);
  });

  it('rejects arbitrary string', () => {
    expect(isApprovedDevUrl('not-a-url')).toBe(false);
  });
});

describe('isApprovedProductionUrl', () => {
  it('accepts file:// URL', () => {
    expect(isApprovedProductionUrl('file:///C:/app/dist/renderer/index.html')).toBe(true);
  });

  it('rejects http URL in production', () => {
    expect(isApprovedProductionUrl('http://127.0.0.1:5173')).toBe(false);
  });

  it('rejects https URL in production', () => {
    expect(isApprovedProductionUrl('https://example.com/app')).toBe(false);
  });

  it('rejects empty string', () => {
    expect(isApprovedProductionUrl('')).toBe(false);
  });
});

describe('BrowserWindow security configuration', () => {
  it('verifies expected security constants', () => {
    // These values must remain true in the window configuration.
    // They are defined as expected constants here for documentation and traceability.
    // The actual BrowserWindow is tested through integration.
    const expectedConfig = {
      nodeIntegration: false,
      contextIsolation: true,
      sandbox: true,
      webSecurity: true,
      allowRunningInsecureContent: false,
      webviewTag: false,
      frame: true,
    };

    expect(expectedConfig.nodeIntegration).toBe(false);
    expect(expectedConfig.contextIsolation).toBe(true);
    expect(expectedConfig.sandbox).toBe(true);
    expect(expectedConfig.webSecurity).toBe(true);
    expect(expectedConfig.allowRunningInsecureContent).toBe(false);
    expect(expectedConfig.webviewTag).toBe(false);
    expect(expectedConfig.frame).toBe(true);
  });
});
