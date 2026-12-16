export interface ResearchEvidenceRecord {
  research_evidence_id: string;
  research_project_id: string;
  research_source_id: string;
  source_revision: string;
  source_locator: string;
  evidence_type: string;
  evidence_text: string;
  strength: string;
  limitations: string;
  freshness_state: string;
  injection_state: string;
  accepted: boolean;
  created_at: string;
}

export interface ResearchClaimRecord {
  research_claim_id: string;
  research_project_id: string;
  claim_text: string;
  claim_type: string;
  support_state: string;
  confidence: number;
  freshness_state: string;
  created_at: string;
}
