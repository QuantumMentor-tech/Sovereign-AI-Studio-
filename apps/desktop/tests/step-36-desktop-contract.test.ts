import { describe, expect, it } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();

describe('Step 36 desktop contract', () => {
  it('registers generation IPC in main.ts and exposes window.sovereign.generation in preload.ts', () => {
    const mainSrc = fs.readFileSync(path.join(ROOT, 'src', 'main', 'main.ts'), 'utf8');
    expect(mainSrc).toContain('registerGenerationIpc(');

    const preloadSrc = fs.readFileSync(path.join(ROOT, 'src', 'preload', 'preload.ts'), 'utf8');
    expect(preloadSrc).toContain('generation:');
    expect(preloadSrc).toContain('GenerationIpcChannels.START_STREAM');
    expect(preloadSrc).toContain('GenerationIpcChannels.GET');
    expect(preloadSrc).toContain('GenerationIpcChannels.CANCEL');
    expect(preloadSrc).toContain('GenerationIpcChannels.EVENT');
  });

  it('renderer generation-context never opens direct EventSource or fetch to backend SSE', () => {
    const ctxSrc = fs.readFileSync(
      path.join(ROOT, 'src', 'renderer', 'generation', 'generation-context.tsx'),
      'utf8',
    );
    expect(ctxSrc).not.toContain('EventSource');
    expect(ctxSrc).not.toContain('/api/v1/generations');
    expect(ctxSrc).not.toContain('127.0.0.1');
  });
});
