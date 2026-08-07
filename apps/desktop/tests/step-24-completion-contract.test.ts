/**
 * Step 24 completion contract.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const MAIN_OBS = path.join(process.cwd(), 'src', 'main', 'observability');
const MAIN_HEALTH = path.join(process.cwd(), 'src', 'main', 'health');
const RENDERER_HEALTH = path.join(process.cwd(), 'src', 'renderer', 'health');
const SHARED = path.join(process.cwd(), 'src', 'shared');

function exists(p: string): boolean { return fs.existsSync(p); }

describe('Step 24 completion contract', () => {
  describe('Main observability files exist', () => {
    it('error-contracts.ts', () => expect(exists(path.join(MAIN_OBS, 'error-contracts.ts'))).toBe(true));
    it('error-mapper.ts', () => expect(exists(path.join(MAIN_OBS, 'error-mapper.ts'))).toBe(true));
    it('correlation.ts', () => expect(exists(path.join(MAIN_OBS, 'correlation.ts'))).toBe(true));
    it('log-redaction.ts', () => expect(exists(path.join(MAIN_OBS, 'log-redaction.ts'))).toBe(true));
    it('log-rotation.ts', () => expect(exists(path.join(MAIN_OBS, 'log-rotation.ts'))).toBe(true));
    it('log-writer.ts', () => expect(exists(path.join(MAIN_OBS, 'log-writer.ts'))).toBe(true));
    it('backend-log-ingestion.ts', () => expect(exists(path.join(MAIN_OBS, 'backend-log-ingestion.ts'))).toBe(true));
  });

  describe('Main health files exist', () => {
    it('backend-health-client.ts', () => expect(exists(path.join(MAIN_HEALTH, 'backend-health-client.ts'))).toBe(true));
    it('health-monitor.ts', () => expect(exists(path.join(MAIN_HEALTH, 'health-monitor.ts'))).toBe(true));
    it('health-store.ts', () => expect(exists(path.join(MAIN_HEALTH, 'health-store.ts'))).toBe(true));
    it('health-ipc.ts', () => expect(exists(path.join(MAIN_HEALTH, 'health-ipc.ts'))).toBe(true));
    it('index.ts', () => expect(exists(path.join(MAIN_HEALTH, 'index.ts'))).toBe(true));
  });

  describe('Shared contracts exist', () => {
    it('health-contracts.ts', () => expect(exists(path.join(SHARED, 'health-contracts.ts'))).toBe(true));
    it('health-ipc-channels.ts', () => expect(exists(path.join(SHARED, 'health-ipc-channels.ts'))).toBe(true));
    it('error-contracts.ts', () => expect(exists(path.join(SHARED, 'error-contracts.ts'))).toBe(true));
  });

  describe('Renderer health files exist', () => {
    it('health-context.tsx', () => expect(exists(path.join(RENDERER_HEALTH, 'health-context.tsx'))).toBe(true));
    it('system-health-panel.tsx', () => expect(exists(path.join(RENDERER_HEALTH, 'system-health-panel.tsx'))).toBe(true));
    it('component-health-row.tsx', () => expect(exists(path.join(RENDERER_HEALTH, 'component-health-row.tsx'))).toBe(true));
  });

  describe('Phase 4 complete — no database', () => {
    it('no SQLite or database package imported in new files', () => {
      const files = [
        path.join(MAIN_HEALTH, 'health-monitor.ts'),
        path.join(MAIN_HEALTH, 'health-store.ts'),
        path.join(MAIN_OBS, 'log-writer.ts'),
      ];
      for (const f of files) {
        const src = fs.readFileSync(f, 'utf8');
        expect(src).not.toMatch(/sqlite|better-sqlite|prisma|typeorm|knex/i);
      }
    });
  });

  describe('No telemetry or remote logging', () => {
    it('log-writer does not reference remote endpoints', () => {
      const src = fs.readFileSync(path.join(MAIN_OBS, 'log-writer.ts'), 'utf8');
      expect(src).not.toMatch(/https?:\/\/(?!127\.0\.0\.1)/);
      expect(src).not.toMatch(/sentry|datadog|newrelic|opentelemetry|amplitude/i);
    });
    it('health-monitor does not upload health', () => {
      const src = fs.readFileSync(path.join(MAIN_HEALTH, 'health-monitor.ts'), 'utf8');
      expect(src).not.toMatch(/https?:\/\/(?!127\.0\.0\.1)/);
    });
  });

  describe('IPC channel count', () => {
    it('health channels are exactly 3', async () => {
      const { HealthIpcChannels } = await import('../src/shared/health-ipc-channels.js');
      expect(Object.keys(HealthIpcChannels)).toHaveLength(3);
    });
    it('task channels are exactly 6', async () => {
      const { TaskIpcChannels } = await import('../src/shared/task-ipc-channels.js');
      expect(Object.keys(TaskIpcChannels)).toHaveLength(6);
    });
  });
});
