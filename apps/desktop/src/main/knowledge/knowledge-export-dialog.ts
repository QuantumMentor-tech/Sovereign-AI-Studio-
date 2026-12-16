import fs from "node:fs/promises";
import type { Dialog } from "electron";

export async function saveSovKnowledgeArchive(
  dialog: Dialog,
  collectionName: string,
  archiveBase64: string
): Promise<{ saved: boolean; safeFilename?: string }> {
  const safeBase = collectionName.replace(/[^A-Za-z0-9_-]/g, "_") || "collection";
  const res = await dialog.showSaveDialog({
    title: "Export Knowledge Collection",
    defaultPath: `${safeBase}.sovknowledge`,
    filters: [{ name: "Sovereign Knowledge Archive", extensions: ["sovknowledge"] }],
  });
  if (res.canceled || !res.filePath) {
    return { saved: false };
  }
  await fs.writeFile(res.filePath, Buffer.from(archiveBase64, "base64"));
  return { saved: true, safeFilename: `${safeBase}.sovknowledge` };
}
