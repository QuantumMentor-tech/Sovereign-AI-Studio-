/**
 * Renderer boundary — Step 23 additions.
 * Verifies step-23 renderer modules don't import Electron or Node APIs.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const RENDERER_ROOT = path.join(process.cwd(), 'src', 'renderer');
const STEP23_FILES = [
  'jobs/job-event-reducer.ts',
  'jobs/job-event-context.tsx',
  'jobs/job-progress-utils.ts',
  'activity/job-progress.tsx',
  'activity/job-cancel-control.tsx',
  'activity/event-stream-status.tsx',
  'activity/job-detail-panel.tsx',
  'activity/activity-page.tsx',
];

function readRenderer(relative: string): string {
  return fs.readFileSync(path.join(RENDERER_ROOT, relative), 'utf8');
}

describe('Renderer boundary — Step 23 files', () => {
  for (const file of STEP23_FILES) {
    it(`${file} does not import electron`, () => {
      const src = readRenderer(file);
      expect(src).not.toMatch(/from ['"]electron['"]/);
      expect(src).not.toMatch(/require\(['"]electron['"]\)/);
    });

    it(`${file} does not import node: builtins directly`, () => {
      const src = readRenderer(file);
      expect(src).not.toMatch(/from ['"]node:/);
    });

    it(`${file} does not expose token, host, or port`, () => {
      const src = readRenderer(file);
      expect(src).not.toMatch(/auth_token|\.token\b|localhost/);
    });
  }
});
