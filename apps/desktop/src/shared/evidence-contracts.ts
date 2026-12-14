export type EvidenceSupportType = "supports" | "contradicts" | "context" | "uncertain";

export interface ResearchEvidenceRecord {
  evidence_id: string;
  source_id: string;
  claim_id: string;
  excerpt: string;
  excerpt_start_hint: string | null;
  safe_summary: string;
  relevance: string;
  support_type: EvidenceSupportType;
  confidence: string;
  created_at: string;
}

export interface SourceComparisonRecord {
  comparison_id: string;
  source_set_id: string;
  topic: string;
  source_ids: string[];
  agreements: string[];
  disagreements: string[];
  date_differences: string[];
  scope_differences: string[];
  evidence_gaps: string[];
  confidence: string;
  created_at: string;
}
