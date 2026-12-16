export interface SearchResultRecord {
  search_result_id: string;
  retrieval_chunk_id: string;
  collection_id: string;
  source_id: string;
  source_revision_id: string;
  source_title: string;
  source_format: string;
  chunk_type: string;
  heading_path: string;
  source_locator: Record<string, unknown>;
  safe_snippet: string;
  keyword_score: number | null;
  vector_score: number | null;
  hybrid_score: number | null;
  keyword_rank: number | null;
  vector_rank: number | null;
  final_rank: number;
  staleness_state: string;
  explanation: Record<string, unknown>;
}

export interface SearchResponsePayload {
  retrieval_mode: string;
  results: SearchResultRecord[];
  total: number;
  warnings: string[];
}
