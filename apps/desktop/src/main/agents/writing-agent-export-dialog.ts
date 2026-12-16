import { dialog } from "electron";

export async function chooseWritingExportPath(defaultFilename: string): Promise<string | null> {
  const res = await dialog.showSaveDialog({
    title: "Export Local Publication Package",
    defaultPath: defaultFilename,
  });
  return res.canceled || !res.filePath ? null : res.filePath;
}
