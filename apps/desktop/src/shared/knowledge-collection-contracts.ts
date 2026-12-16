export type KnowledgeCollectionScope = "project" | "workspace" | "private-user";
export type KnowledgeCollectionStatus = "active" | "archived" | "deleting" | "deleted" | "invalid";

export interface KnowledgeCollectionRecord {
  knowledge_collection_id: string;
  project_id: string | null;
  workspace_id: string | null;
  name: string;
  description: string;
  scope: KnowledgeCollectionScope;
  status: KnowledgeCollectionStatus;
  source_count: number;
  document_count: number;
  section_count: number;
  table_count: number;
  total_normalized_characters: number;
  revision: number;
  created_at: string;
  updated_at: string;
  archived_at: string | null;
}
