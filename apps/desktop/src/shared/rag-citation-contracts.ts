export interface RagCitationRecord {
  citation_id: string;
  rag_run_id: string;
  citation_label: string;
  source_id: string;
  source_revision_id: string;
  retrieval_chunk_id: string;
  source_title: string;
  source_locator: Record<string, unknown>;
  evidence_block_id: string;
  excerpt_digest: string;
  freshness_state: string;
  created_at: string;
}

export interface RagClaimRecord {
  claim_id: string;
  rag_run_id: string;
  claim_text: string;
  claim_type: string;
  citation_labels: string[];
  support_state: string;
  confidence: string;
}

export interface RagValidationRecord {
  validation_id: string;
  rag_run_id: string;
  valid: boolean;
  citation_count: number;
  unsupported_claim_count: number;
  contradiction_count: number;
  warnings: string[];
  errors: string[];
  validated_at: string;
}
