import { dialog } from "electron";
import { writeFile } from "node:fs/promises";

export async function saveDiagnosticArchiveWithDialog(
  archiveBase64: string,
  defaultName: string
): Promise<{ saved: boolean; cancelled: boolean }> {
  const result = await dialog.showSaveDialog({
    title: "Export Sanitized Diagnostics",
    defaultPath: `${defaultName}.sovdiagnostic`,
    filters: [{ name: "Sovereign Diagnostics", extensions: ["sovdiagnostic"] }],
  });
  if (result.canceled || !result.filePath) {
    return { saved: false, cancelled: true };
  }
  const buf = Buffer.from(archiveBase64, "base64");
  await writeFile(result.filePath, buf);
  return { saved: true, cancelled: false };
}
