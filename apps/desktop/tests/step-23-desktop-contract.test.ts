/**
 * Step 23 desktop contract — structural/file verification.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const MAIN_JOBS = path.join(process.cwd(), 'src', 'main', 'jobs');
const RENDERER_JOBS = path.join(process.cwd(), 'src', 'renderer', 'jobs');
const RENDERER_ACTIVITY = path.join(process.cwd(), 'src', 'renderer', 'activity');
const SHARED = path.join(process.cwd(), 'src', 'shared');

function exists(p: string): boolean {
  return fs.existsSync(p);
}

function read(p: string): string {
  return fs.readFileSync(p, 'utf8');
}

describe('Step 23 desktop contract', () => {
  describe('New main-process files exist', () => {
    it('job-event-parser.ts exists', () => {
      expect(exists(path.join(MAIN_JOBS, 'job-event-parser.ts'))).toBe(true);
    });
    it('job-event-store.ts exists', () => {
      expect(exists(path.join(MAIN_JOBS, 'job-event-store.ts'))).toBe(true);
    });
    it('backend-job-event-stream.ts exists', () => {
      expect(exists(path.join(MAIN_JOBS, 'backend-job-event-stream.ts'))).toBe(true);
    });
  });

  describe('New renderer files exist', () => {
    it('job-event-reducer.ts exists', () => {
      expect(exists(path.join(RENDERER_JOBS, 'job-event-reducer.ts'))).toBe(true);
    });
    it('job-event-context.tsx exists', () => {
      expect(exists(path.join(RENDERER_JOBS, 'job-event-context.tsx'))).toBe(true);
    });
    it('job-progress-utils.ts exists', () => {
      expect(exists(path.join(RENDERER_JOBS, 'job-progress-utils.ts'))).toBe(true);
    });
    it('job-cancel-control.tsx exists', () => {
      expect(exists(path.join(RENDERER_ACTIVITY, 'job-cancel-control.tsx'))).toBe(true);
    });
    it('job-progress.tsx exists', () => {
      expect(exists(path.join(RENDERER_ACTIVITY, 'job-progress.tsx'))).toBe(true);
    });
    it('event-stream-status.tsx exists', () => {
      expect(exists(path.join(RENDERER_ACTIVITY, 'event-stream-status.tsx'))).toBe(true);
    });
  });

  describe('New shared files exist', () => {
    it('job-event-contracts.ts exists', () => {
      expect(exists(path.join(SHARED, 'job-event-contracts.ts'))).toBe(true);
    });
    it('job-event-protocol.ts exists', () => {
      expect(exists(path.join(SHARED, 'job-event-protocol.ts'))).toBe(true);
    });
  });

  describe('task-contracts.ts step 23 additions', () => {
    it('exports CANCELLABLE_JOB_STATES', () => {
      const src = read(path.join(SHARED, 'task-contracts.ts'));
      expect(src).toMatch(/CANCELLABLE_JOB_STATES/);
    });
    it('includes cancelling state', () => {
      const src = read(path.join(SHARED, 'task-contracts.ts'));
      expect(src).toMatch(/cancelling/);
    });
    it('includes cancelled state', () => {
      const src = read(path.join(SHARED, 'task-contracts.ts'));
      expect(src).toMatch(/cancelled/);
    });
    it('JobSnapshot has progress field', () => {
      const src = read(path.join(SHARED, 'task-contracts.ts'));
      expect(src).toMatch(/progress\?:/);
    });
  });

  describe('preload bridge has step 23 methods', () => {
    it('preload.ts has cancel method', () => {
      const src = read(path.join(process.cwd(), 'src', 'preload', 'preload.ts'));
      expect(src).toMatch(/cancel:/);
    });
    it('preload.ts has onEvent method', () => {
      const src = read(path.join(process.cwd(), 'src', 'preload', 'preload.ts'));
      expect(src).toMatch(/onEvent:/);
    });
  });

  describe('task-ipc-channels.ts has 6 channels', () => {
    it('CANCEL_JOB channel exists', () => {
      const src = read(path.join(SHARED, 'task-ipc-channels.ts'));
      expect(src).toMatch(/CANCEL_JOB/);
    });
    it('JOB_EVENT channel exists', () => {
      const src = read(path.join(SHARED, 'task-ipc-channels.ts'));
      expect(src).toMatch(/JOB_EVENT/);
    });
  });

  describe('activity-page.tsx uses SSE (no 1s polling)', () => {
    it('does not use setInterval for 1s polling', () => {
      const src = read(path.join(RENDERER_ACTIVITY, 'activity-page.tsx'));
      // FALLBACK_INTERVAL_MS should be 5s not 1s
      expect(src).not.toMatch(/1[_,]000.*poll|poll.*1[_,]000/i);
    });
    it('imports JobEventProvider', () => {
      const src = read(path.join(RENDERER_ACTIVITY, 'activity-page.tsx'));
      expect(src).toMatch(/JobEventProvider/);
    });
  });
});
