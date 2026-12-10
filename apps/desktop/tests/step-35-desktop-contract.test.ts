import { describe, expect, it } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { SessionIpcChannels } from '../src/shared/session-ipc-channels.js';
import { NAVIGATION_ITEMS } from '../src/renderer/navigation/navigation-registry.js';

const ROOT = process.cwd();

describe('Step 35 desktop contract', () => {
  it('keeps top-level route count at 9', () => {
    expect(NAVIGATION_ITEMS).toHaveLength(9);
  });

  it('registers session IPC in main.ts and exposes 22 channels in preload.ts', () => {
    const mainSrc = fs.readFileSync(path.join(ROOT, 'src', 'main', 'main.ts'), 'utf8');
    expect(mainSrc).toContain('registerSessionIpc(');

    const preloadSrc = fs.readFileSync(path.join(ROOT, 'src', 'preload', 'preload.ts'), 'utf8');
    expect(preloadSrc).toContain('promptTemplates:');
    expect(preloadSrc).toContain('generationPresets:');
    expect(preloadSrc).toContain('sessions:');
    const matches = preloadSrc.match(/SessionIpcChannels\.\w+/g);
    expect(matches?.length).toBe(Object.keys(SessionIpcChannels).length);
  });

  it('backend-session-client uses node:http and 127.0.0.1 only', () => {
    const clientSrc = fs.readFileSync(
      path.join(ROOT, 'src', 'main', 'sessions', 'backend-session-client.ts'),
      'utf8',
    );
    expect(clientSrc).toContain("from 'node:http'");
    expect(clientSrc).toContain('127.0.0.1');
    expect(clientSrc).toContain('MAX_RESPONSE_BYTES');
  });

  it('session-context does not use browser storage for drafts', () => {
    const ctxSrc = fs.readFileSync(
      path.join(ROOT, 'src', 'renderer', 'sessions', 'session-context.tsx'),
      'utf8',
    );
    expect(ctxSrc).not.toContain('localStorage');
    expect(ctxSrc).not.toContain('sessionStorage');
    expect(ctxSrc).not.toContain('indexedDB');
  });
});
