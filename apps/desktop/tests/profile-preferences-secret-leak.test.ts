/**
 * Profile and preferences secret leak prevention — Step 26.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();
const SHARED = path.join(ROOT, 'src', 'shared');
const MAIN_PROFILE = path.join(ROOT, 'src', 'main', 'profile');
const RENDERER_PROFILE = path.join(ROOT, 'src', 'renderer', 'profile');
const RENDERER_PREFS = path.join(ROOT, 'src', 'renderer', 'preferences');

function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Profile secret leak prevention', () => {
  it('profile-contracts.ts has no password, email, avatar, or api_key fields', () => {
    const src = read(path.join(SHARED, 'profile-contracts.ts'));
    // Specifically check no sensitive credential fields exist
    expect(src).not.toMatch(/password|email|avatar|api_key|credential/i);
    // Verify no authentication token fields (auth_token, access_token, etc.)
    expect(src).not.toMatch(/auth_token|access_token|bearer_token/i);
  });

  it('preferences-contracts.ts has no theme, api_key, or provider fields', () => {
    const src = read(path.join(SHARED, 'preferences-contracts.ts'));
    expect(src).not.toMatch(/theme.*selector|api_key|provider_key/i);
  });

  it('backend-profile-client uses Bearer token only in Authorization header', () => {
    const src = read(path.join(MAIN_PROFILE, 'backend-profile-client.ts'));
    expect(src).toContain('Authorization');
    expect(src).not.toMatch(/\?.*token=|token.*query/i);
  });

  it('profile-context does not use localStorage', () => {
    const src = read(path.join(RENDERER_PROFILE, 'profile-context.tsx'));
    expect(src).not.toMatch(/localStorage|sessionStorage|indexedDB/i);
  });

  it('preferences-context does not use localStorage', () => {
    const src = read(path.join(RENDERER_PREFS, 'preferences-context.tsx'));
    expect(src).not.toMatch(/localStorage|sessionStorage|indexedDB/i);
  });

  it('profile-form has no email or password input', () => {
    const src = read(path.join(RENDERER_PROFILE, 'profile-form.tsx'));
    expect(src).not.toMatch(/type="email"|type="password"/i);
  });

  it('profile-ipc-channels has no database or token channel', () => {
    const src = read(path.join(SHARED, 'profile-ipc-channels.ts'));
    expect(src).not.toMatch(/database|token|secret|password/i);
  });
});
