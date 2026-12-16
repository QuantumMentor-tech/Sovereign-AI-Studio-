export interface KnowledgeRevisionRecord {
  source_revision_id: string;
  source_id: string;
  knowledge_collection_id: string;
  revision_number: number;
  source_digest: string;
  normalized_digest: string;
  format: string;
  size_bytes: number;
  validation_state: string;
  ingestion_state: string;
  normalization_version: string;
  index_stale: boolean;
  created_at: string;
  superseded_at: string | null;
}

export interface KnowledgeSectionRecord {
  knowledge_section_id: string;
  normalized_document_id: string;
  source_revision_id: string;
  knowledge_collection_id: string;
  section_index: number;
  section_type: string;
  heading: string;
  normalized_text: string;
  source_locator: Record<string, unknown>;
  character_count: number;
  content_digest: string;
  created_at: string;
}

export interface KnowledgeTableRecord {
  knowledge_table_id: string;
  normalized_document_id: string;
  source_revision_id: string;
  knowledge_collection_id: string;
  table_index: number;
  title: string;
  column_headers: string[];
  row_count: number;
  column_count: number;
  preview_rows: string[][];
  source_locator: Record<string, unknown>;
  content_digest: string;
  created_at: string;
}
