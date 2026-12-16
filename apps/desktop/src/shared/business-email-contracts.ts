export type EmailDraftStatus =
  | "draft"
  | "review-required"
  | "ready-for-user"
  | "exported"
  | "archived";

export interface BusinessRecipient {
  recipient_id: string;
  display_name: string;
  email_address: string;
  organization: string;
  role: string;
  internal_or_external: string;
  confidentiality_clearance: string;
}

export interface BusinessEmailDraftRecord {
  business_email_draft_id: string;
  project_id: string;
  draft_type: string;
  to: BusinessRecipient[];
  cc: BusinessRecipient[];
  bcc: BusinessRecipient[];
  subject: string;
  plain_text_body: string;
  safe_html_body: string;
  attachment_references: string[];
  confidentiality: string;
  risk_level: string;
  recipient_review_state: string;
  content_review_state: string;
  status: EmailDraftStatus;
  revision: number;
  created_at: string;
  updated_at: string;
}
