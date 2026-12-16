import type { BrowserWindow, Dialog } from "electron";

export async function confirmProjectMemoryAction(
  dialog: Dialog,
  win: BrowserWindow | null,
  title: string,
  detail: string
): Promise<boolean> {
  const opts = {
    type: "question" as const,
    buttons: ["Cancel", "Confirm"],
    defaultId: 0,
    cancelId: 0,
    title,
    message: title,
    detail,
  };
  const res = win ? await dialog.showMessageBox(win, opts) : await dialog.showMessageBox(opts);
  return res.response === 1;
}
