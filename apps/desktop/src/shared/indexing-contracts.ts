export interface CollectionIndexStateRecord {
  knowledge_collection_id: string;
  active_generation_id: string | null;
  chunking_profile_id: string;
  embedding_profile_id: string | null;
  chunks_state: string;
  keyword_state: string;
  vectors_state: string;
  hybrid_state: string;
  chunk_count: number;
  vector_dimension: number;
  stale: boolean;
  stale_reason: string | null;
  last_completed_at: string | null;
  updated_at: string;
}

export interface RetrievalIndexJobRecord {
  job_id: string;
  knowledge_collection_id: string;
  generation_id: string;
  job_type: string;
  state: string;
  current_stage: string;
  chunks_created: number;
  vectors_created: number;
  error_message: string | null;
  cancel_requested: boolean;
  created_at: string;
  updated_at: string;
  completed_at: string | null;
}
