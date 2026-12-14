export interface DocumentRecord {
  document_id: string;
  workspace_root_id: string;
  safe_filename: string;
  declared_format: string;
  detected_format: string;
  capability_state: string;
  title: string;
  author: string;
  page_count: number;
  section_count: number;
  paragraph_count: number;
  table_count: number;
  link_count: number;
  extraction_confidence: string;
  content_digest: string;
  warnings: string[];
  preview: {
    headings?: string[];
    paragraphs?: string[];
    text_excerpt?: string;
  };
  created_at: string;
  updated_at: string;
}
