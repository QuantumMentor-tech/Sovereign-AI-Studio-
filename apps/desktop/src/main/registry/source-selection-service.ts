/**
 * Native file dialog service — Step 28.
 * Electron main owns the dialog. Renderer cannot control filters or paths.
 */
import { dialog } from 'electron';
import * as path from 'node:path';
import * as fs from 'node:fs';
import type { RegistryEntityKind, SourceSelectionOutcome } from '../../shared/registry-contracts.js';
import { createSelectionToken } from './source-selection-token-store.js';

const DIALOG_FILTERS: Record<RegistryEntityKind, Electron.FileFilter[]> = {
  model: [
    { name: 'Model files', extensions: ['gguf', 'safetensors', 'pt', 'pth', 'onnx'] },
    { name: 'All files', extensions: ['*'] },
  ],
  dataset: [
    { name: 'Dataset files', extensions: ['jsonl', 'json', 'csv', 'parquet', 'txt'] },
    { name: 'All files', extensions: ['*'] },
  ],
  artifact: [
    { name: 'Artifact files', extensions: ['md', 'txt', 'json', 'yaml', 'yml', 'pdf', 'png', 'jpg', 'jpeg', 'webp', 'zip'] },
    { name: 'All files', extensions: ['*'] },
  ],
};

export async function selectSourceFile(
  entity_kind: RegistryEntityKind,
): Promise<SourceSelectionOutcome> {
  const result = await dialog.showOpenDialog({
    properties: ['openFile'],
    filters: DIALOG_FILTERS[entity_kind],
    // No defaultPath — never renderer-controlled
    title: `Select ${entity_kind} file`,
  });

  if (result.canceled || result.filePaths.length === 0) {
    return { cancelled: true };
  }

  const absolute_path = result.filePaths[0]!;
  const safe_name = path.basename(absolute_path);
  const detected_extension = path.extname(absolute_path).toLowerCase();

  let size_bytes = 0;
  try {
    const stat = fs.statSync(absolute_path);
    size_bytes = stat.size;
  } catch {
    // File may have disappeared — token still created, validation at backend
  }

  const entry = createSelectionToken(entity_kind, absolute_path, safe_name, size_bytes, detected_extension);

  return {
    selection_token: entry.token,
    safe_name: entry.safe_name,
    size_bytes: entry.size_bytes,
    detected_extension: entry.detected_extension,
    entity_kind: entry.entity_kind,
    expires_at: entry.expires_at.toISOString(),
  };
}
