export interface RagTransferPreviewRecord {
  preview_id: string;
  rag_run_id: string;
  provider: string;
  model: string;
  source_count: number;
  evidence_count: number;
  memory_categories: string[];
  sensitivity: string;
  approx_chars: number;
  approx_tokens: number;
  estimated_cost_usd: number;
  redaction_results: string[];
  blocked_content: string[];
  evidence_digest: string;
  status: string;
  expires_at: string;
  created_at: string;
}
