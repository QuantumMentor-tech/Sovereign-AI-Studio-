export interface SeoAuditFinding {
  finding_id: string;
  audit_id: string;
  category: string;
  severity: string;
  description: string;
  recommendation: string;
}

export interface SeoAuditRecord {
  audit_id: string;
  project_id: string;
  audited_source: string;
  audit_scope: string;
  pages_reviewed: number;
  crawl_limitations: string;
  status: string;
  findings?: SeoAuditFinding[];
  created_at: string;
}
