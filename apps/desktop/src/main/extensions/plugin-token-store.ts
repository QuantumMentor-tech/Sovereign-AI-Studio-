import crypto from "node:crypto";

interface TokenEntry {
  privatePath: string;
  safeFilename: string;
  sizeBytes: number;
  expiresAtMs: number;
}

export class PluginPackageTokenStore {
  private readonly tokens = new Map<string, TokenEntry>();
  private readonly ttlMs: number;

  constructor(ttlMs: number = 10 * 60 * 1000) {
    this.ttlMs = ttlMs;
  }

  issue(privatePath: string, safeFilename: string, sizeBytes: number) {
    const token = `plgsel_${crypto.randomBytes(12).toString("hex")}`;
    const expiresAtMs = Date.now() + this.ttlMs;
    this.tokens.set(token, { privatePath, safeFilename, sizeBytes, expiresAtMs });
    return {
      selection_token: token,
      safe_filename: safeFilename,
      size_bytes: sizeBytes,
      expires_at: new Date(expiresAtMs).toISOString(),
    };
  }

  resolve(token: string, consume: boolean = false): string {
    const entry = this.tokens.get(token);
    if (!entry) {
      throw new Error("Invalid or expired plugin selection token.");
    }
    if (Date.now() > entry.expiresAtMs) {
      this.tokens.delete(token);
      throw new Error("Plugin selection token has expired.");
    }
    if (consume) {
      this.tokens.delete(token);
    }
    return entry.privatePath;
  }
}
