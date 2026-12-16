import { dialog } from 'electron';

export async function chooseEvaluationReportExportPath(runId: string): Promise<string | null> {
  const result = await dialog.showSaveDialog({
    title: 'Export Sanitized Evaluation Report',
    defaultPath: `evaluation-report-${runId}.json`,
    filters: [{ name: 'JSON', extensions: ['json'] }],
  });
  if (result.canceled || !result.filePath) {
    return null;
  }
  return result.filePath;
}
