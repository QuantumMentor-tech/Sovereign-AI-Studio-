export interface EmailAttachmentMetadata {
  attachment_id: string;
  safe_filename: string;
  declared_content_type: string;
  size_bytes: number;
  inline: boolean;
  content_id_present: boolean;
  risk_state: string;
  extractable: boolean;
}

export interface EmailMessageRecord {
  email_message_id: string;
  workspace_root_id: string | null;
  safe_filename: string;
  message_id_header: string;
  from_addr: string;
  to: string[];
  cc: string[];
  subject: string;
  sent_at: string | null;
  html_body_state: string;
  attachment_count: number;
  attachments: EmailAttachmentMetadata[];
  security_warnings: string[];
  sanitized_preview_text: string;
  content_digest: string;
  created_at: string;
}

export interface EmailDraftRecord {
  draft_id: string;
  in_reply_to: string | null;
  references: string[];
  to: string[];
  cc: string[];
  bcc: string[];
  subject: string;
  plain_text_body: string;
  html_body: string | null;
  attachment_references: string[];
  security_warnings: string[];
  status: "draft";
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface CreateEmailDraftRequest {
  to: string[];
  cc?: string[];
  bcc?: string[];
  subject: string;
  plain_text_body: string;
  in_reply_to?: string | null;
  references?: string[];
}

export interface UpdateEmailDraftRequest {
  expected_revision: number;
  to: string[];
  cc: string[];
  bcc: string[];
  subject: string;
  plain_text_body: string;
}
