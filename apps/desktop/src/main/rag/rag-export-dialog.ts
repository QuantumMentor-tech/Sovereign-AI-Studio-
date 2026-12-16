import fs from "node:fs/promises";
import type { Dialog } from "electron";

export async function saveRagEvidenceExport(
  dialog: Dialog,
  ragRunId: string,
  content: string,
  format: string
): Promise<{ saved: boolean }> {
  const ext = format === "markdown" ? "md" : "json";
  const res = await dialog.showSaveDialog({
    title: "Export RAG Evidence and Citations",
    defaultPath: `${ragRunId}-evidence.${ext}`,
    filters: [{ name: ext.toUpperCase(), extensions: [ext] }],
  });
  if (res.canceled || !res.filePath) {
    return { saved: false };
  }
  await fs.writeFile(res.filePath, content, "utf-8");
  return { saved: true };
}
