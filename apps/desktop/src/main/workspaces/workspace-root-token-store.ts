import { randomUUID } from "node:crypto";

interface StoredSelection {
  canonicalPath: string;
  safeName: string;
  expiresAtMs: number;
}

const TOKEN_TTL_MS = 5 * 60 * 1000;

export class WorkspaceRootTokenStore {
  private readonly tokens = new Map<string, StoredSelection>();

  issue(canonicalPath: string, safeName: string): { selection_token: string; safe_name: string; expires_at: string } {
    const token = randomUUID();
    const expiresAtMs = Date.now() + TOKEN_TTL_MS;
    this.tokens.set(token, { canonicalPath, safeName, expiresAtMs });
    return {
      selection_token: token,
      safe_name: safeName,
      expires_at: new Date(expiresAtMs).toISOString(),
    };
  }

  consume(token: string): { canonicalPath: string; safeName: string } {
    const entry = this.tokens.get(token);
    this.tokens.delete(token);
    if (!entry) {
      throw new Error("Invalid or already used workspace selection token.");
    }
    if (Date.now() > entry.expiresAtMs) {
      throw new Error("Workspace selection token has expired.");
    }
    return { canonicalPath: entry.canonicalPath, safeName: entry.safeName };
  }

  clearAll(): void {
    this.tokens.clear();
  }
}
