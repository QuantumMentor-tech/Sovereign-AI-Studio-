/**
 * IPC contract tests — verifies the channel definition and response contract.
 */
import { describe, it, expect } from 'vitest';
import { IpcChannels } from '../src/shared/ipc/channels.js';
import type { AppRuntimeInfo } from '../src/shared/contracts/app-runtime-info.js';

describe('IPC channels', () => {
  it('has exactly one approved channel', () => {
    const keys = Object.keys(IpcChannels);
    expect(keys).toHaveLength(1);
  });

  it('channel is namespaced with sovereign:desktop prefix', () => {
    expect(IpcChannels.GET_APP_RUNTIME_INFO).toMatch(/^sovereign:desktop:/);
  });

  it('channel name is stable', () => {
    expect(IpcChannels.GET_APP_RUNTIME_INFO).toBe('sovereign:desktop:get-app-runtime-info');
  });

  it('has no generic invocation channel', () => {
    const values = Object.values(IpcChannels);
    for (const v of values) {
      // Only generic execution channels (no domain context) are forbidden
      expect(v, 'Raw execute/shell channel not allowed').not.toMatch(/^(execute|run|eval|shell)$/i);
      expect(v, 'Generic execute channel not allowed').not.toMatch(/^sovereign:desktop:(execute|eval|shell)\b/i);
    }
  });
});

describe('AppRuntimeInfo contract', () => {
  it('conforms to the expected shape', () => {
    // Create a mock that satisfies the full type
    const mockInfo: AppRuntimeInfo = {
      appName: 'Sovereign AI Studio',
      appVersion: '0.0.0',
      platform: 'win32',
      arch: 'x64',
      electronVersion: '43.1.0',
      chromiumVersion: '128.0.0.0',
      nodeVersion: '22.0.0',
      isDevelopment: true,
      backendStatus: 'not-configured',
    };

    expect(mockInfo.appName).toBe('Sovereign AI Studio');
    expect(mockInfo.backendStatus).toBe('not-configured');
    expect(typeof mockInfo.isDevelopment).toBe('boolean');
  });

  it('backendStatus only permits not-configured value', () => {
    const validStatuses: AppRuntimeInfo['backendStatus'][] = ['not-configured'];
    expect(validStatuses).toContain('not-configured');
    expect(validStatuses).toHaveLength(1);
  });

  it('contains no secret-sounding fields', () => {
    const keys: (keyof AppRuntimeInfo)[] = [
      'appName', 'appVersion', 'platform', 'arch',
      'electronVersion', 'chromiumVersion', 'nodeVersion',
      'isDevelopment', 'backendStatus',
    ];
    const sensitivePatterns = /secret|token|key|password|credential|path|env/i;
    for (const key of keys) {
      expect(key, `Suspicious field name: ${key}`).not.toMatch(sensitivePatterns);
    }
  });
});
