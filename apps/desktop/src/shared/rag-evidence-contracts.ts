export interface RagEvidenceBlockRecord {
  evidence_block_id: string;
  rag_run_id: string;
  retrieval_chunk_id: string;
  collection_id: string;
  source_id: string;
  source_revision_id: string;
  source_title: string;
  source_format: string;
  heading_path: string;
  source_locator: Record<string, unknown>;
  evidence_text: string;
  content_digest: string;
  retrieval_mode: string;
  retrieval_rank: number;
  freshness_state: string;
  sensitivity: string;
  injection_state: string;
  included: boolean;
  exclusion_reason: string | null;
  token_estimate: number;
  selected_at: string;
}
