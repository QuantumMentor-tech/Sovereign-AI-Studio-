import { dialog } from "electron";

export async function chooseMarketingExportPath(defaultFilename: string): Promise<string | null> {
  const res = await dialog.showSaveDialog({
    title: "Export Local Marketing Package",
    defaultPath: defaultFilename,
  });
  return res.canceled || !res.filePath ? null : res.filePath;
}
