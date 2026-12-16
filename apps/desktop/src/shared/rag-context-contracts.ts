export interface RagContextBlockRecord {
  context_block_id: string;
  rag_run_id: string;
  block_type: string;
  source_reference: string;
  trust_level: string;
  token_estimate: number;
  priority: number;
  inclusion_reason: string;
  content_digest: string;
  position: number;
}
