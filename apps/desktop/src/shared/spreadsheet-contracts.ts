export interface WorksheetPreview {
  worksheet_id: string;
  name: string;
  row_count: number;
  column_count: number;
  hidden: boolean;
  formula_count: number;
  preview_rows: string[][];
}

export interface SpreadsheetRecord {
  workbook_id: string;
  workspace_root_id: string;
  safe_filename: string;
  format: string;
  worksheet_count: number;
  formula_count: number;
  external_link_count: number;
  macro_state: string;
  calculation_state: string;
  content_digest: string;
  warnings: string[];
  worksheets: WorksheetPreview[];
  created_at: string;
  updated_at: string;
}
