import { dialog } from "electron";

export async function chooseBusinessExportPath(defaultFilename: string): Promise<string | null> {
  const res = await dialog.showSaveDialog({
    title: "Export Local Business Draft",
    defaultPath: defaultFilename,
  });
  return res.canceled || !res.filePath ? null : res.filePath;
}
