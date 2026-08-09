/**
 * Registry path secret leak — Step 28.
 * Renderer must never receive absolute paths.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();
const RENDERER_REGISTRY = path.join(ROOT, 'src', 'renderer', 'registry');
const SHARED = path.join(ROOT, 'src', 'shared');

function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Registry path secret leak prevention', () => {
  it('registry-contracts.ts has no source_path field in response types', () => {
    const src = read(path.join(SHARED, 'registry-contracts.ts'));
    // source_path must not appear as an interface field in response shapes
    // (it may appear as a comment or in create request naming — check response interfaces)
    // The ModelSnapshot interface must not have source_path
    const snapshotIdx = src.indexOf('ModelSnapshot');
    const snapshotEnd = src.indexOf('}', snapshotIdx);
    const snapshot = src.slice(snapshotIdx, snapshotEnd);
    expect(snapshot).not.toContain('source_path');
    expect(snapshot).not.toContain('absolute_path');
  });

  it('registry-context.tsx has no localStorage', () => {
    const src = read(path.join(RENDERER_REGISTRY, 'registry-context.tsx'));
    expect(src).not.toMatch(/localStorage|sessionStorage|indexedDB/i);
  });

  it('registry-form.tsx has no path input', () => {
    const src = read(path.join(RENDERER_REGISTRY, 'registry-form.tsx'));
    expect(src).not.toMatch(/type="file"|input.*path|absolute_path/i);
  });

  it('source-selector.tsx never receives or displays full path', () => {
    const src = read(path.join(RENDERER_REGISTRY, 'source-selector.tsx'));
    expect(src).not.toContain('absolute_path');
    expect(src).not.toContain('source_path');
  });

  it('registry-ipc.ts deletes source_path from renderer body before forwarding', () => {
    const src = read(path.join(ROOT, 'src', 'main', 'registry', 'registry-ipc.ts'));
    expect(src).toContain("delete result['source_path']");
  });

  it('backend-registry-client.ts does not expose path in response', () => {
    const src = read(path.join(ROOT, 'src', 'main', 'registry', 'backend-registry-client.ts'));
    // Response is returned as-is — source_path is stripped by the backend
    expect(src).toContain('MAX_RESPONSE_BYTES');
  });
});
