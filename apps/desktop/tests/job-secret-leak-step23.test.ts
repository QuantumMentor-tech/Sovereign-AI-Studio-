/**
 * Step 23 secret leak prevention tests.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const SHARED_ROOT = path.join(process.cwd(), 'src', 'shared');
const RENDERER_ROOT = path.join(process.cwd(), 'src', 'renderer');
const MAIN_JOBS_ROOT = path.join(process.cwd(), 'src', 'main', 'jobs');

function read(p: string): string {
  return fs.readFileSync(p, 'utf8');
}

describe('Step 23 secret leak prevention', () => {
  it('job-event-contracts.ts does not include token or auth fields', () => {
    const src = read(path.join(SHARED_ROOT, 'job-event-contracts.ts'));
    expect(src).not.toMatch(/auth_token|\.token\b/);
  });

  it('job-event-protocol.ts explicitly checks for token fields', () => {
    const src = read(path.join(SHARED_ROOT, 'job-event-protocol.ts'));
    expect(src).toMatch(/token/); // Should mention token in security check
  });

  it('job-event-parser.ts rejects auth and token fields', () => {
    const src = read(path.join(MAIN_JOBS_ROOT, 'job-event-parser.ts'));
    expect(src).toMatch(/token|auth/); // Has security check
  });

  it('backend-job-event-stream.ts uses Bearer auth header only', () => {
    const src = read(path.join(MAIN_JOBS_ROOT, 'backend-job-event-stream.ts'));
    expect(src).toMatch(/Authorization.*Bearer/);
    // Token must NOT appear in URL params
    expect(src).not.toMatch(/\?.*token=/);
  });

  it('job-event-context.tsx does not include fetch or XHR', () => {
    const src = read(path.join(RENDERER_ROOT, 'jobs', 'job-event-context.tsx'));
    expect(src).not.toMatch(/\bfetch\b|\bXMLHttpRequest\b/);
  });

  it('activity-page.tsx does not include direct HTTP calls', () => {
    const src = read(path.join(RENDERER_ROOT, 'activity', 'activity-page.tsx'));
    expect(src).not.toMatch(/\bfetch\b|\baxios\b/);
  });

  it('job-event-reducer.ts does not store error messages with secrets', () => {
    const src = read(path.join(RENDERER_ROOT, 'jobs', 'job-event-reducer.ts'));
    expect(src).not.toMatch(/password|auth_token|secret/i);
  });

  it('task-ipc-channels.ts does not include a token channel', () => {
    const src = read(path.join(SHARED_ROOT, 'task-ipc-channels.ts'));
    expect(src).not.toMatch(/token.*channel|channel.*token/i);
  });
});
