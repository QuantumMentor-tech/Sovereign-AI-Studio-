export interface BusinessDocumentRecord {
  document_id: string;
  project_id: string;
  document_type: string;
  title: string;
  confidentiality: string;
  risk_level: string;
  content: string;
  review_warning?: string | null;
  status: string;
  revision: number;
  created_at: string;
  updated_at: string;
}
