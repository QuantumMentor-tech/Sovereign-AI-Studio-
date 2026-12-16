import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";
import type { Dialog } from "electron";
import type { LocalSourceSelectionToken } from "../../shared/knowledge-source-contracts.js";

interface StoredSelection {
  filePath: string;
  safeFilename: string;
  detectedFormat: string;
  sizeBytes: number;
  expiresAtMs: number;
  operation: string;
}

const SELECTION_TTL_MS = 5 * 60 * 1000;

export class LocalSourceTokenStore {
  private readonly tokens = new Map<string, StoredSelection>();

  async selectLocalSource(dialog: Dialog): Promise<LocalSourceSelectionToken | null> {
    const res = await dialog.showOpenDialog({
      properties: ["openFile"],
      title: "Select Local Knowledge Source",
    });
    if (res.canceled || res.filePaths.length === 0) {
      return null;
    }
    const filePath = res.filePaths[0];
    const stat = await fs.stat(filePath);
    const safeFilename = path.basename(filePath);
    const ext = path.extname(safeFilename).replace(/^\./, "").toLowerCase() || "txt";
    const token = crypto.randomUUID();
    const expiresAtMs = Date.now() + SELECTION_TTL_MS;

    this.tokens.set(token, {
      filePath,
      safeFilename,
      detectedFormat: ext,
      sizeBytes: stat.size,
      expiresAtMs,
      operation: "knowledge:register-source",
    });

    return {
      selection_token: token,
      safe_filename: safeFilename,
      detected_format: ext,
      size_bytes: stat.size,
      expires_at: new Date(expiresAtMs).toISOString(),
    };
  }

  async consumeToken(token: string, expectedOperation = "knowledge:register-source"): Promise<{
    safeFilename: string;
    detectedFormat: string;
    contentBase64: string;
  }> {
    const entry = this.tokens.get(token);
    this.tokens.delete(token); // Single-use: always clear immediately
    if (!entry) {
      throw new Error("Invalid or already-consumed file selection token.");
    }
    if (entry.operation !== expectedOperation) {
      throw new Error("Selection token operation mismatch.");
    }
    if (Date.now() > entry.expiresAtMs) {
      throw new Error("File selection token expired (5-minute limit).");
    }
    const bytes = await fs.readFile(entry.filePath);
    return {
      safeFilename: entry.safeFilename,
      detectedFormat: entry.detectedFormat,
      contentBase64: bytes.toString("base64"),
    };
  }
}
