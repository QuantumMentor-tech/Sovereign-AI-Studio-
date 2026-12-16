import { dialog } from "electron";

export async function chooseResearchExportPath(defaultFilename: string): Promise<string | null> {
  const res = await dialog.showSaveDialog({
    title: "Export Local Research Report",
    defaultPath: defaultFilename,
  });
  return res.canceled || !res.filePath ? null : res.filePath;
}
